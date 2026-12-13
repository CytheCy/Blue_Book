"""Local process adapters. llama.cpp uses a private UNIX socket, with no TCP listener."""
from contextlib import suppress
import http.client
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import tempfile
import time

import psutil

from .install import CACHE, MANIFEST, MODELS, model_dir
from .interface import Request, Result, schema, validate_output
from .prompts import messages


class UnixHTTP(http.client.HTTPConnection):
    def __init__(self, path, timeout=120):
        super().__init__("localhost", timeout=timeout)
        self.path = path

    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX)
        self.sock.settimeout(self.timeout)
        self.sock.connect(self.path)


class Worker:
    def __init__(self, key, threads, log, offline=True, nice=0):
        if type(threads) is not int or not 1 <= threads <= 32:
            raise ValueError("Invalid thread count")
        self.key = key
        self.threads = threads
        self.log = Path(log)
        self.offline = offline
        self.nice = nice
        self.process = None
        self.load_s = None

    def spawn(self, command, **streams):
        if self.offline:
            command = ["unshare", "-Urn", "--", *command]
        if self.nice:
            command = ["nice", "-n", str(self.nice), *command]
        self.log.parent.mkdir(parents=True, exist_ok=True)
        env = {k: v for k, v in os.environ.items() if not k.startswith(("LLAMA_ARG_", "GGML_"))}
        env.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", TOKENIZERS_PARALLELISM="false")
        with self.log.open("ab") as err:
            self.process = subprocess.Popen(command, stderr=err, env=env, start_new_session=True, **streams)

    def snapshot(self):
        root = psutil.Process(self.process.pid)
        members = [root, *root.children(recursive=True)]
        rss = cpu = 0.0
        for member in members:
            with suppress(psutil.NoSuchProcess):
                rss += member.memory_info().rss
                t = member.cpu_times()
                cpu += t.user + t.system
        return {"rss_mib": rss / 2**20, "cpu_s": cpu}

    def close(self):
        process = self.process
        if process is None:
            return
        if process.poll() is None:
            with suppress(ProcessLookupError):
                os.killpg(process.pid, signal.SIGTERM)
            try:
                process.wait(timeout=1.5)
            except subprocess.TimeoutExpired:
                with suppress(ProcessLookupError):
                    os.killpg(process.pid, signal.SIGKILL)
                process.wait(timeout=3)
        for pipe in (process.stdin, process.stdout):
            if pipe is not None:
                pipe.close()

    def __enter__(self):
        return self

    def __exit__(self, *error):
        self.close()


class Llama(Worker):
    context = 2048

    def __init__(self, key, threads, log, offline=True, nice=0, model_path=None):
        super().__init__(key, threads, log, offline, nice)
        model = model_path or model_dir(key) / MODELS[key]["files"][0][0]
        if not model.is_file():
            raise FileNotFoundError(model)
        self.directory = tempfile.TemporaryDirectory(prefix="bb7a-")
        self.socket = str(Path(self.directory.name) / "llama.sock")
        runtime = MANIFEST["runtime"]["version"]
        binary = CACHE / runtime / f"llama-{runtime}" / "llama-server"
        command = [str(binary), "--model", str(model), "--host", self.socket,
                   "--offline", "--no-ui", "--no-ui-mcp-proxy", "-ngl", "0", "-t", str(threads), "-tb", str(threads),
                   "-c", str(self.context), "-np", "1", "-b", "256", "-ub", "128",
                   "--poll", "0", "--no-context-shift", "--cache-ram", "0", "--reasoning", "off"]
        start = time.perf_counter()
        try:
            self.spawn(command, stdout=subprocess.DEVNULL)
            while time.perf_counter() - start < 55:
                if self.process.poll() is not None:
                    raise RuntimeError(f"llama.cpp exited during load. See {self.log}")
                conn = UnixHTTP(self.socket, 0.25)
                try:
                    conn.request("GET", "/health")
                    response = conn.getresponse()
                    if response.status == 200:
                        self.load_s = time.perf_counter() - start
                        return
                except (OSError, http.client.HTTPException):
                    pass
                finally:
                    conn.close()
                time.sleep(0.05)
            raise TimeoutError("llama.cpp startup deadline")
        except BaseException:
            self.close()
            raise

    def close(self):
        super().close()
        self.directory.cleanup()

    def analyze(self, request: Request, constrained=True):
        request.validate()
        max_tokens = {"A": 80, "B": 160, "C": 360}[request.mode]
        payload = {"messages": messages(request), "temperature": 0, "seed": 42, "stream": True,
                   "max_tokens": max_tokens, "cache_prompt": False, "timings_per_token": True}
        if constrained:
            payload["response_format"] = {"type": "json_schema", "json_schema": {"schema": schema(request.mode)}}
        output = []
        total = 0
        generated = None
        done = False
        finish = None
        timings = {}
        start = time.perf_counter()
        conn = UnixHTTP(self.socket)
        try:
            conn.request("POST", "/v1/chat/completions", json.dumps(payload),
                         {"Content-Type": "application/json"})
            response = conn.getresponse()
            if response.status != 200:
                detail = response.read(1000).decode(errors="replace")
                if response.status == 400 and ("context" in detail.lower() or "tokens" in detail.lower()):
                    return Result(request.revision, status="input_token_limit", problems=[detail],
                                  metrics={"wall_s": time.perf_counter() - start}, document_offset=request.document_offset)
                raise RuntimeError(f"llama.cpp HTTP {response.status}: {detail}")
            for line in iter(lambda: response.readline(65537), b""):
                if len(line) > 65536:
                    raise ValueError("Oversized server event")
                if time.perf_counter() - start > 180:
                    raise TimeoutError("llama.cpp request deadline")
                if not line.startswith(b"data: "):
                    continue
                if line.strip() == b"data: [DONE]":
                    done = True
                    break
                event = json.loads(line[6:])
                if "error" in event:
                    raise RuntimeError(str(event["error"]))
                timings = event.get("timings", timings)
                for choice in event.get("choices", []):
                    finish = choice.get("finish_reason") or finish
                    delta = choice.get("delta", {})
                    content = delta.get("content") or ""
                    if generated is None and (content or delta.get("reasoning_content")):
                        generated = time.perf_counter() - start
                    total += len(content.encode())
                    if total > 16384:
                        raise ValueError("Stream exceeded output limit")
                    output.append(content)
        finally:
            conn.close()
        metrics = {"wall_s": time.perf_counter() - start, "first_token_s": generated,
                   "max_tokens": max_tokens, "finish_reason": finish, **timings}
        result = validate_output(request, "".join(output), metrics)
        if not done or finish == "length":
            result.status = "truncated"
            result.findings.clear()
            result.problems.append("Incomplete generation")
        return result


class Onnx(Worker):
    def __init__(self, key, threads, log, offline=True, nice=0):
        super().__init__(key, threads, log, offline, nice)
        for filename, _, _ in MODELS[key]["files"]:
            if not (model_dir(key) / filename).is_file():
                raise FileNotFoundError(model_dir(key) / filename)
        start = time.perf_counter()
        try:
            self.spawn([sys.executable, "-m", "tools.stage7a.t5_worker", str(model_dir(key)), str(threads)],
                       stdout=subprocess.PIPE, stdin=subprocess.PIPE, text=True)
            if self.receive() != {"ready": True}:
                raise RuntimeError("ONNX worker failed to initialize")
            self.load_s = time.perf_counter() - start
        except BaseException:
            self.close()
            raise

    def receive(self):
        from select import select

        if not select([self.process.stdout], [], [], 120)[0]:
            raise TimeoutError("ONNX worker response deadline")
        line = self.process.stdout.readline(18000)
        if not line or not line.endswith("\n"):
            raise RuntimeError(f"ONNX worker stopped or returned an oversized message. See {self.log}")
        return json.loads(line)

    def analyze(self, request):
        from .interface import changes, make_finding, protected_edit

        request.validate()
        if request.mode != "B":
            return Result(request.revision, abstain=True, status="unsupported_mode", document_offset=request.document_offset)
        start = time.perf_counter()
        self.process.stdin.write(json.dumps({"text": request.text}) + "\n")
        self.process.stdin.flush()
        reply = self.receive()
        elapsed = time.perf_counter() - start
        output = reply.get("text", "")
        result = Result(request.revision, raw=output, metrics={"wall_s": elapsed, **reply.get("metrics", {})},
                        document_offset=request.document_offset)
        if reply.get("error"):
            result.status = reply["error"]
            return result
        if not output:
            result.status = "empty_correction"
            return result
        edits = changes(request.text, output)
        if not edits:
            return result
        # Present the entire rewrite as one proposal, with its changed region as the anchor.
        left, right = edits[0][0], edits[-1][1]
        if left == right:
            left = max(0, left - 1)
            right = max(right, 1)
        replacement = output[left:len(output) - (len(request.text) - right)]
        original = request.text[left:right]
        if protected_edit(request, left, original, replacement):
            result.status = "rejected_fields"
            result.problems.append("Protected dialogue or vocabulary violation")
            return result
        result.findings.append(make_finding(request, left, right, "grammar", "unclassified_edit",
                                            edit=replacement))
        return result


def provider(key, threads, log, offline=True, nice=0):
    cls = Llama if MODELS[key]["provider"] == "llama" else Onnx
    return cls(key, threads, log, offline, nice)
