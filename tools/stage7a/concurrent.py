"""Run the existing native Stage 6 workloads alongside a separate AI process."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, suppress
import json
import os
from pathlib import Path
import signal
import subprocess
import threading
import time

import psutil

from .benchmark import OUTPUT, selection, write_line
from .interface import Request
from .providers import provider


def stats(*roots):
    processes = {}
    for root in roots:
        if root is None:
            continue
        with suppress(psutil.NoSuchProcess):
            proc = psutil.Process(root.pid)
            processes.update((p.pid, p) for p in [proc, *proc.children(recursive=True)])
    rss, cpu = 0, 0
    for proc in processes.values():
        with suppress(psutil.NoSuchProcess):
            rss += proc.memory_info().rss
            times = proc.cpu_times()
            cpu += times.user + times.system
    return {"rss_mib": rss / 2**20, "cpu_s": cpu}


def run_workload(args, key, threads, rep, workload):
    label = f"concurrent-{key}-t{threads}-{workload}-{rep}"
    with ExitStack() as resources:
        model = None
        state = {"requests": [], "current": None, "active": False}
        stop = threading.Event()
        if key != "off":
            model = resources.enter_context(provider(key, threads, args.output / "runtime" / f"{label}.log",
                                                     nice=args.nice))
            def work():
                rep = 0
                while not stop.is_set():
                    state["current"] = time.monotonic()
                    state["active"] = True
                    try:
                        result = model.analyze(Request(selection(250, rep), rep, "C"))
                    except (OSError, RuntimeError, ValueError) as exc:
                        state["requests"].append({"error": str(exc)})
                        break
                    finally:
                        state["active"] = False
                    state["requests"].append({"status": result.status, **result.metrics})
                    rep += 1

            executor = resources.enter_context(ThreadPoolExecutor(max_workers=1))
            active = executor.submit(work)
            resources.callback(model.close)
            resources.callback(stop.set)
        program = (["tools/benchmark_stage6b_gui.py", "--child", "100000", "all", "--extended"]
                   if workload == "100k" else
                   (["tools/probe_stage6c.py", "busy"] if workload == "busy" else
                    ["tools/probe_stage6_stability.py"]))
        env = dict(os.environ, QT_QPA_PLATFORM="wayland", BLUE_BOOK_CORPUS=args.corpus)
        stdout = resources.enter_context((args.output / (label + ".stdout")).open("w+"))
        stderr = resources.enter_context((args.output / (label + ".stderr")).open("w+"))
        started = time.monotonic()
        editor = subprocess.Popen([args.editor_python, *program], env=env, stdout=stdout, stderr=stderr,
                                  start_new_session=True)
        peak = 0
        previous = {}
        cpu_delta = 0.0
        samples = []
        cancellation = None
        try:
            while editor.poll() is None:
                sample = stats(editor, model.process if model else None)
                peak = max(peak, sample["rss_mib"])
                cpu_delta = sample["cpu_s"] - previous.get("cpu_s", sample["cpu_s"])
                samples.append({"elapsed_s": time.monotonic() - started, **sample, "delta_cpu_s": cpu_delta})
                previous = sample
                if time.monotonic() - started > 600:
                    raise TimeoutError("Editor benchmark exceeded 600 seconds")
                if (workload == "busy" and model and state["active"] and cancellation is None
                        and time.monotonic() - started > 4):
                    stop.set()
                    tick = time.monotonic()
                    model.close()
                    cancellation = {"seconds": time.monotonic() - tick,
                                    "editor_alive": editor.poll() is None,
                                    "ai_in_flight_for_s": tick - state["current"] if state["current"] else None}
                time.sleep(.10)
        finally:
            if editor.poll() is None:
                os.killpg(editor.pid, signal.SIGTERM)
                editor.wait(timeout=10)
        ai_in_flight_at_editor_exit = state["active"]
        if model:
            stop.set()
            model.close()
            active.result(timeout=10)
        stdout.seek(0)
        content = stdout.read()
        try:
            measured = json.loads(content)
        except json.JSONDecodeError:
            measured = None
        result = {"model": key, "threads": threads, "nice": args.nice, "workload": workload,
                  "repetition": rep, "editor_returncode": editor.returncode, "editor": measured,
                  "combined_peak_rss_mib": peak, "cancellation": cancellation,
                  "ai_requests": state["requests"], "samples": samples,
                  "ai_in_flight_at_editor_exit": ai_in_flight_at_editor_exit}
        write_line(args.output / "concurrent.jsonl", result)
        print(label, "exit", editor.returncode, flush=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--model", default="off")
    cli.add_argument("--threads", type=int, default=2)
    cli.add_argument("--nice", type=int, default=5)
    cli.add_argument("--repeats", type=int, default=3)
    cli.add_argument("--workload", nargs="+", choices=("100k", "busy", "stability"),
                     default=("100k", "busy", "stability"))
    cli.add_argument("--editor-python", default=".venv/bin/python")
    cli.add_argument("--output", type=Path, default=OUTPUT)
    cli.add_argument("--corpus", choices=("repeated", "unique"), default="repeated")
    args = cli.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for workload in args.workload:
        for rep in range(args.repeats):
            run_workload(args, args.model, args.threads, rep, workload)


if __name__ == "__main__":
    main()
