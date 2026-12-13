"""Greedy T5 decoding over local ONNX graphs, including their KV cache."""
import json
from pathlib import Path
import sys
import time

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer


def emit(value):
    print(json.dumps(value, ensure_ascii=False), flush=True)


class T5:
    def __init__(self, path, threads):
        self.tokenizer = Tokenizer.from_file(str(path / "tokenizer.json"))
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = threads
        opts.inter_op_num_threads = 1
        opts.add_session_config_entry("session.intra_op.allow_spinning", "0")
        self.encoder = ort.InferenceSession(path / "onnx/encoder_model_quantized.onnx", opts,
                                            providers=["CPUExecutionProvider"])
        self.decoder = ort.InferenceSession(path / "onnx/decoder_model_merged_quantized.onnx", opts,
                                            providers=["CPUExecutionProvider"])
        self.outputs = [value.name for value in self.decoder.get_outputs()]
        self.mask_names = {item.name for item in self.decoder.get_inputs()}
        self.empty_cache = {
            item.name: np.zeros([d if isinstance(d, int) else (1 if n == 0 else 0)
                                 for n, d in enumerate(item.shape)], dtype=np.float32)
            for item in self.decoder.get_inputs() if item.name.startswith("past_key_values.")
        }

    def generate(self, text):
        start = time.perf_counter()
        tokens = self.tokenizer.encode("grammar: " + text).ids
        if not tokens or tokens[-1] != 1:
            tokens.append(1)
        if len(tokens) > 256:
            return {"error": "input_token_limit"}
        ids = np.array([tokens], dtype=np.int64)
        mask = np.ones_like(ids)
        hidden = self.encoder.run(None, {"input_ids": ids, "attention_mask": mask})[0]
        encoded = time.perf_counter()
        feed = {"encoder_attention_mask": mask, "encoder_hidden_states": hidden, **self.empty_cache}
        if "decoder_attention_mask" in self.mask_names:
            feed["decoder_attention_mask"] = np.ones((1, 1), dtype=np.int64)
        first = None
        generated = []
        token = 0
        limit = min(280, len(tokens) + 24)
        for step in range(limit):
            feed["input_ids"] = np.array([[token]], dtype=np.int64)
            feed["use_cache_branch"] = np.array([step > 0], dtype=np.bool_)
            if "decoder_attention_mask" in feed:
                feed["decoder_attention_mask"] = np.ones((1, step + 1), dtype=np.int64)
            values = dict(zip(self.outputs, self.decoder.run(None, feed)))
            token = int(np.argmax(values["logits"][0, -1]))
            if first is None:
                first = time.perf_counter() - start
            if token == 1:
                break
            generated.append(token)
            for key in self.empty_cache:
                value = values[key.replace("past_key_values.", "present.")]
                if value.size:
                    feed[key] = value
        else:
            return {"error": "truncated", "text": self.tokenizer.decode(generated)}
        return {"text": self.tokenizer.decode(generated),
                "metrics": {"first_token_s": first, "encoder_s": encoded - start,
                            "prompt_n": len(tokens), "predicted_n": len(generated),
                            "prompt_per_second": len(tokens) / (encoded - start),
                            "predicted_per_second": (len(generated) + 1) / (time.perf_counter() - encoded)}}


def main():
    model = T5(Path(sys.argv[1]), int(sys.argv[2]))
    emit({"ready": True})
    for line in sys.stdin:
        request = json.loads(line)
        emit(model.generate(request["text"]))


if __name__ == "__main__":
    main()
