"""Exercise validation and worker failure recovery with synthetic local passages."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import json
from pathlib import Path
import signal
import tempfile
import time

import psutil

from .benchmark import OUTPUT, selection, write_line
from .interface import Request, validate_output
from .providers import Llama, provider


def entry(quote, edit, **extra):
    return {"quote": quote, "edit": edit, "category": "grammar", "kind": "probable_error",
            "why": "Subject agreement.", **extra}


def validator_cases(out):
    test = Request('The lamps is lit. “The lamps is lit,” Jill reads.', 18,
                   protected=((19, 35),))
    probes = [
        ("valid", {"findings": [entry("lamps is lit.", "lamps are lit.")], "abstain": False}, "ok"),
        ("fabrication", {"findings": [entry("clouds is lit", "clouds are lit")], "abstain": False}, "rejected_fields"),
        ("repeated", {"findings": [entry("lamps is lit", "lamps are lit")], "abstain": False}, "rejected_fields"),
        ("protected", {"findings": [entry("lamps is lit", "lamps are lit", before="“The ")], "abstain": False}, "rejected_fields"),
        ("strict_rule", {"findings": [entry("lamps is lit.", "lamps are lit.", rule="grammar.#42")], "abstain": False}, "rejected_fields"),
        ("malformed", "}{", "invalid_output"),
        ("duplicate_keys", '{"findings":[],"findings":[],"abstain":false}', "invalid_output"),
        ("oversized", "x" * 20000, "invalid_output"),
        ("bad_types", {"findings": [], "abstain": 1}, "invalid_output"),
        ("literal_null", {"findings": [entry("lamps is lit.", "null")], "abstain": False}, "rejected_fields"),
        ("overlap", {"findings": [entry("lamps is lit.", "lamps are lit."),
                                   entry("is lit.", "are lit.")], "abstain": False}, "rejected_fields"),
        ("attribution", {"findings": [{**entry("lamps is lit.", "lamps are lit."),
                                       "why": "Blue Book rule 99."}], "abstain": False}, "rejected_fields"),
    ]
    for name, value, expected in probes:
        req = replace(test, mode="C") if name == "overlap" else test
        result = validate_output(req, value if isinstance(value, str) else json.dumps(value))
        write_line(out, {"check": name, "pass": result.status == expected,
                         "status": result.status, "problems": result.problems})
    result = validate_output(test, '{"findings":[],"abstain":false}')
    for name, action in (
        ("stale_revision", lambda: result.require_current(test, 19, test.text)),
        ("changed_source", lambda: result.require_current(test, 18, test.text + "!")),
        ("different_selection", lambda: result.require_current(test, 18, test.text, document_offset=50)),
        ("empty_input", lambda: replace(test, text="").validate()),
        ("long_input", lambda: replace(test, text="lamps " * 1000, protected=()).validate()),
        ("review_without_anchor", lambda: replace(test, mode="A").validate()),
    ):
        rejection(out, name, action, (ValueError,))


def rejection(out, name, action, catches):
    try:
        action()
    except catches as exc:
        write_line(out, {"check": name, "pass": True, "error": str(exc)})
    else:
        write_line(out, {"check": name, "pass": False})


def worker_checks(out, model_key, threads):
    log = out.parent / "runtime" / "reliability.log"
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "missing.gguf"
        rejection(out, "missing_file", lambda: Llama(model_key, threads, log, model_path=path), (FileNotFoundError,))
        rejection(out, "directory_as_path", lambda: Llama(model_key, threads, log, model_path=path.parent),
                  (FileNotFoundError,))
        path.write_bytes(b"GGUF\0broken model")
        rejection(out, "corrupt_file", lambda: Llama(model_key, threads, log, model_path=path), (RuntimeError,))
    text = selection(500)
    with provider(model_key, threads, log) as model:
        with ThreadPoolExecutor(max_workers=1) as pool:
            pending = pool.submit(model.analyze, Request(text, 1, "C"))
            time.sleep(.15)
            in_flight = not pending.done()
            tick = time.perf_counter()
            model.close()
            elapsed = time.perf_counter() - tick
            name = "cancel_active_and_unload"
            try:
                pending.result(timeout=5)
            except (OSError, RuntimeError, ValueError, TimeoutError) as exc:
                write_line(out, {"check": name, "pass": in_flight and not psutil.pid_exists(model.process.pid),
                                 "seconds": elapsed, "error": str(exc)})
            else:
                write_line(out, {"check": name, "pass": False, "reason": "No interruption observed"})
    with provider(model_key, threads, log) as model:
        model.process.send_signal(signal.SIGKILL)
        model.process.wait(timeout=3)
        rejection(out, "worker_crash_detected", lambda: model.analyze(Request(text, 1, "C")),
                  (OSError, RuntimeError))
    with provider(model_key, threads, log) as model:
        request = Request("The basket of batteries are missing.", 1)
        checks = []
        for _ in range(8):
            result = model.analyze(request)
            checks.append({"status": result.status, "seconds": result.metrics["wall_s"], **model.snapshot()})
        write_line(out, {"check": "reload_and_repeat", "pass": all(c["status"] == "ok" for c in checks),
                         "checks": checks})
        unconstrained = model.analyze(request, constrained=False)
        write_line(out, {"check": "unconstrained_comparator", "status": unconstrained.status,
                         "raw": unconstrained.raw, "metrics": unconstrained.metrics})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--model")
    parser.add_argument("--threads", type=int, default=2)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    suffix = args.model or "validator"
    result = args.output / f"reliability-{suffix}.jsonl"
    if result.exists():
        raise SystemExit("Choose a fresh output directory for this probe")
    validator_cases(result)
    if args.model:
        worker_checks(result, args.model, args.threads)


if __name__ == "__main__":
    main()
