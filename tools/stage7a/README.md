# Blue_Book Stage 7A laboratory

Run commands from the repository root. The experimental adapters import catalog and region helpers from the deterministic engine. The editor, rule engine and production virtual environment require no changes.

```bash
tools/stage7a/setup.sh --jobs 3
export STAGE7A_PY="${BLUE_BOOK_STAGE7A_CACHE:-${XDG_CACHE_HOME:-$HOME/.cache}/blue-book/stage7a}/venv/bin/python"
.venv/bin/python -m tools.stage7a.baseline artifacts/stage7a/baseline.jsonl
"$STAGE7A_PY" -m tools.stage7a.benchmark smoke --models granite350-q4 qwen08-q4 qwen2-q4 t5-int8
"$STAGE7A_PY" -m tools.stage7a.benchmark quality --threads 4
"$STAGE7A_PY" -m tools.stage7a.benchmark review --threads 4 --limit 14
"$STAGE7A_PY" -m tools.stage7a.benchmark performance --threads 4 --cold-cache
"$STAGE7A_PY" -m tools.stage7a.score
```

Use `--section all` to run the entire 505-passage holdout or `--section development` to work on the separate development cases. The default fixed panel is recorded in data/panel-v1.json. Benchmark JSONL files resume by case identity under the same settings. Choose a fresh output directory when changing prompts, settings, data or runtime. A second quantization or thread count gets its own result filename. For performance sweeps, run independent invocations at 1, 2, 4 and 8 threads. Performance reports an observed maximum at small sample sizes. The model cache defaults to the XDG cache or ~/.cache/blue-book/stage7a. The manifest contains expected artifact SHA-256 values verified by the installer. The Fedora x86-64 install needs Python 3.12, uv, curl and approximately 5.8 GB of weights for the measured configurations. The optional Granite 3B Q5 download is available through an explicit model argument.

```bash
"$STAGE7A_PY" -m tools.stage7a.reliability --model qwen08-q4
"$STAGE7A_PY" -m tools.stage7a.concurrent --model off
"$STAGE7A_PY" -m tools.stage7a.concurrent --model qwen08-q4 --threads 2 --nice 5
.venv/bin/python tools/review_fiction.py \
  artifacts/stage7a/human-quality-qwen08-q4-t4.json \
  artifacts/stage7a/qwen08-human-review.json
```

Concurrent tests run the existing automated native Wayland benchmarks against a visible editor and temporary settings. Use an active KDE session. Keep manual activity and other benchmark runs clear during latency measurements. The optional range installer uses `--segments 8` for a host with slow per-connection model downloads. Files are accepted only after length and SHA-256 match. Run one installer per cache at a time. Model execution itself uses workers with their own Linux network namespaces. The namespace must be supported by the test host. The server binds a private UNIX socket and the ONNX worker uses pipes.

The holdout combines exact authored annotations, inherited regression labels, and historical prose presumed acceptable. Use `python -m tools.stage7a.dataset` to verify deterministic reassembly of the frozen files. A published passage is never scored as confirmed clean by the authored-case metrics. Counts of samples, exact corrections, validation failures, paired review verdicts, and uncertainty appear in the generated summary. Keep the independent editor's results separate from the original annotations.

See [research](../../docs/stage-7a-research.md) and [reference-machine report](../../docs/stage-7a-report.md).
