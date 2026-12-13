"""Resumable quality, contextual review, ablation and CPU trials."""
import argparse
from collections import defaultdict
from contextlib import suppress
from dataclasses import asdict
import json
import os
from pathlib import Path
import platform
import random
import threading
import time

import psutil

from .dataset import load, protected
from .install import CACHE, MODELS, model_dir
from .interface import Anchor, Request
from .providers import provider

OUTPUT = Path("artifacts/stage7a")
DEFAULT_MODELS = ("granite350-q4", "qwen08-q4", "qwen2-q4", "qwen2-q5",
                  "granite-q4", "t5-int8")


def write_line(path, value):
    with path.open("a") as stream:
        stream.write(json.dumps(value, ensure_ascii=False) + "\n")


def read_lines(path):
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text().splitlines()]


def target_span(case, item):
    if case["location"] is None:
        return False
    lo, hi = case["location"]
    start, end = item["start"], item["end"]
    return max(lo, start) < min(hi, end) or (start == end and lo <= start <= hi)


class Sample:
    """Capture process-tree RSS without running inside the target process."""
    def __init__(self, model):
        self.model = model
        self.stop = threading.Event()
        self.values = []
        self.thread = threading.Thread(target=self.sample, daemon=True)

    def sample(self):
        while not self.stop.is_set():
            with suppress(psutil.NoSuchProcess, ProcessLookupError):
                self.values.append(self.model.snapshot())
            self.stop.wait(0.1)

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *error):
        self.stop.set()
        self.thread.join()

    def peak(self):
        return max((v["rss_mib"] for v in self.values), default=None)


def request_for(case, revision, mode="B", variant="full", anchor=None):
    # B uses no rule hints, findings, or adjudication labels.
    guidance = ()
    if mode == "A" and variant != "plain" and anchor.rule_id:
        guidance = (anchor.rule_id,)
    context = variant in ("context", "full")
    return Request(case["text"], revision, mode, preceding=case["preceding"] if context else "",
                   following=case["following"] if context else "", guidance=guidance,
                   profile=case["profile"] if variant == "full" else "General Fiction",
                   findings=(anchor,) if anchor else (),
                   protected=tuple(map(tuple, case["protected"])))


def panel_cases(section):
    holdout = load("holdout-v1.jsonl")
    if section == "development":
        return load("development-v1.jsonl")
    panel = {i: n for n, i in enumerate(load("panel-v1.json"))}
    core = sorted((r for r in holdout if r["id"] in panel), key=lambda r: panel[r["id"]])
    # Let partial runs cover different categories before filling in paired variants.
    groups = defaultdict(list)
    for case in core:
        groups[case["group"]].append(case)
    items = [group[n] for n in range(max(map(len, groups.values()))) for group in groups.values() if n < len(group)]
    if section == "all":
        items.extend(r for r in holdout if r["id"] not in panel)
    return items


def quality(model, args, path):
    previous = {r["id"] for r in read_lines(path)}
    if args.cases:
        source = {r["id"]: r for r in load("holdout-v1.jsonl")}
        unknown = set(args.cases) - source.keys()
        if unknown:
            raise ValueError(f"Unknown holdout IDs: {sorted(unknown)}")
        candidates = [source[key] for key in dict.fromkeys(args.cases)]
    else:
        candidates = panel_cases(args.section)
    rows = [r for r in candidates if r["id"] not in previous]
    if args.limit:
        rows = rows[:args.limit]
    for index, case in enumerate(rows):
        req = request_for(case, len(previous) + index)
        result = model.analyze(req)
        write_line(path, {"id": case["id"], **asdict(result)})
        if index % 10 == 9:
            print(model.key, path.name, index + 1, "/", len(rows), flush=True)


def review(model, args, path):
    if MODELS[model.key]["provider"] != "llama":
        return
    previous = {(r["id"], r["anchor"]["start"], r["anchor"]["rule_id"], r["variant"])
                for r in read_lines(path)}
    deterministic = {r["id"]: r["findings"] for r in read_lines(args.output / "baseline.jsonl")}
    if not deterministic:
        raise ValueError("Mode A requires the deterministic baseline")
    targets = []
    for case in panel_cases("panel"):
        if case["label"] not in ("error", "clean", "preference", "ambiguity"):
            continue
        for finding in deterministic[case["id"]]:
            category, rule = finding["category"], finding["rule_id"]
            if category == "spelling" or rule.startswith("custom.") or not rule:
                continue
            expected = case["label"] in ("error", "preference") and target_span(case, finding)
            targets.append((case, {
                "start": finding["start"], "end": finding["end"], "category": category,
                "rule_id": rule, "explanation": "Review this suspected " + category + " issue.",
            }, expected, "deterministic"))
            break
    if args.limit:
        targets = targets[:args.limit]
    # Interleave predefined controls with the observed candidates. Controls represent
    # plausible proposals and are tracked distinctly from actual engine findings.
    controls = {
        "original-049": ("who lives in Seattle", "commas.supplement"),
        "original-051": ("who lives in Seattle", "commas.supplement"),
        "original-074": ("sees", "style.filter"),
        "original-074-author": ("sees", "style.filter"),
        "original-039": ("and enters", "commas.compound"),
        "original-075": ("sees", "style.filter"),
        "original-076": ("watches", "style.filter"),
        "original-079": ("probably", "style.weasel"),
        "original-085": ("is closed", "style.passive"),
    }
    fixtures = {c["id"]: c for c in load("holdout-v1.jsonl")}
    control_targets = []
    chosen_controls = list(controls.items())
    if args.control_limit:
        chosen_controls = chosen_controls[:args.control_limit]
    for case_id, (quote, rule) in chosen_controls:
        case = fixtures[case_id]
        start = case["text"].index(quote)
        control_targets.append((case, {
            "start": start, "end": start + len(quote), "category": rule.split(".")[0],
            "rule_id": rule, "explanation": "Review this suspected " + rule.split(".")[0] + " issue.",
        }, case["label"] in ("error", "preference"), "controlled"))
    targets = [target for pair in zip(targets, control_targets) for target in pair] + (
        targets[len(control_targets):] + control_targets[len(targets):]
    )
    for index, (case, anchor, expected, origin) in enumerate(targets):
        variants = ["plain", "rule", "context", "full"]
        random.Random(711 + index).shuffle(variants)
        for variant in variants:
            key = (case["id"], anchor["start"], anchor["rule_id"], variant)
            if key in previous:
                continue
            req = request_for(case, index, "A", variant, Anchor(**anchor))
            output = model.analyze(req)
            write_line(path, dict(id=case["id"], variant=variant, expected_support=expected,
                                  anchor=anchor, origin=origin, **asdict(output)))


STORY = """The doors to the north platform was open at midnight.
Mara pockets the ticket she bought before the storm arrived.
Across the canal, one narrow window still holds a light.
A boy beside the gates counts the ships by sound.
He keeps his eyes shut until another bell begins ringing.
The first bell belongs to the ferry across the water.
The second warns pedestrians that the bridge is about to rise.
Nobody knows who has been ringing the bell near the old mill.
A postcard slides out of the ticket sleeve when Mara pulls the flap back.
The front depicts a pier that burned down before she was old enough to remember.
Someone has marked three houses on the back of the card in green ink.
One of them stands at the end of the lane where her cousin used to live.
The wind drives spray across the platform and into the waiting room.
An employee brings out a broom and sweeps the water into the gutter.
Mara leaves him a coin beneath the cracked saucer on the bench.
She drags her bag toward the stairs before the ferry can turn around.
Below her, ropes slap the pilings while the crew lower the ramp.
A woman in a waterproof coat waits beside a bundle of soaked blankets.
She asks whether the crossing will stop at the little island before the harbor.
The captain points at a chalkboard that bears the names of all the stops.
Mara can read the first two names from the top of the steps.
She has to walk down to the dock before she can read the third.
The island is there, though somebody has almost rubbed its name away.
A gust lifts one corner of the blankets and exposes the handle of a basket.
The woman kneels and tucks the cloth carefully around the handle.
From the other side of the boat, a man calls out the remaining destinations.
Mara lifts her bag when the captain waves the passengers forward.
A narrow space opens between two crates near the back of the boat.
She sits there and slides the postcard beneath the strap of her bag.
The lamp at the stern flickers when the engine catches.
The boy above the landing opens his eyes as the boat passes under him.
He watches until the light behind the ferry dwindles to a faint blur.
For a while he can hear the engine beneath the sounds of the harbor.
Then the wind shifts, and the bell at the old mill sounds again.
By then Mara has unfolded the map she brought from the mainland.
She keeps one finger on the road that runs uphill from the southern pier.
The card is still damp where the first splash struck her coat at the crossing.
She dries it against her sleeve before comparing the houses with the map.
One street has two names, written in different inks several years apart.
The older name is the one her cousin always uses in his letters.
Mara traces the road until she reaches the culvert behind the abandoned station.
A gate on the map marks the place where the private lanes begin.
Below decks another passenger drops a book on the stairs and picks it up.
By the time Mara looks up, the old ferry terminal has disappeared.
The island ahead shows a single light at the top of its hill.
She puts both papers away and waits for the captain to slow the engine."""
FIRST = STORY.splitlines()[0]


def selection(size, variation=0):
    sentences = STORY.splitlines()
    # Keep complete sentences, using the nearest prefix to the target word count.
    samples = [" ".join(sentences[:index]) for index in range(1, len(sentences) + 1)]
    text = min(samples, key=lambda t: abs(len(t.split()) - size))
    if variation % 2:
        text = text.replace("Mara", "Mira").replace("midnight", "dawn")
    return text


def performance(model, args, path):
    sampled = Sample(model)
    idle = model.snapshot()
    prior = {(r["size"], r["rep"], r["mode"]) for r in read_lines(path) if "size" in r}
    with sampled:
        for rep in range(args.repeats):
            for size in args.sizes:
                mode = "C" if MODELS[model.key]["provider"] == "llama" else "B"
                text = selection(size, rep)
                anchor = Anchor(0, len(FIRST), "grammar", "grammar.agreement")
                tests = []
                if mode in args.modes and (size, rep, mode) not in prior:
                    tests.append((mode, Request(text, rep, mode, protected=tuple(protected(text, "performance")))))
                if size == 20 and mode == "C" and "A" in args.modes and (size, rep, "A") not in prior:
                    tests.append(("A", Request(FIRST, rep, "A", findings=(anchor,))))
                for mode, req in tests:
                    cpu = model.snapshot()["cpu_s"]
                    outcome = model.analyze(req)
                    usage = model.snapshot()["cpu_s"] - cpu
                    expected = req.text.replace(" was open", " were open", 1)
                    exact_edit = any(
                        f.suggested_replacement is not None
                        and req.text[:f.start] + f.suggested_replacement + req.text[f.end:] == expected
                        for f in outcome.findings
                    )
                    write_line(path, dict(id=f"{size}-{rep}-{mode}", size=size, words=len(req.text.split()),
                                          rep=rep, mode=mode, expected_error="was → were", exact_edit=exact_edit,
                                          request_text=req.text,
                                          cpu_s=usage, cpu_pct=100 * usage / outcome.metrics["wall_s"],
                                          **asdict(outcome)))
    write_line(path, {"event": "session", "idle_rss_mib": idle["rss_mib"],
                      "peak_rss_mib": sampled.peak(), "load_s": model.load_s,
                      "rss_samples": len(sampled.values), "cold_cache_advised": args.cold_cache})


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("task", choices=("quality", "review", "performance", "smoke"))
    cli.add_argument("--models", nargs="+", choices=tuple(MODELS), default=DEFAULT_MODELS)
    cli.add_argument("--threads", type=int, default=4)
    cli.add_argument("--repeats", type=int, default=3)
    cli.add_argument("--sizes", nargs="+", type=int, choices=(20, 50, 100, 250, 500),
                     default=(20, 50, 100, 250, 500))
    cli.add_argument("--modes", nargs="+", choices=("A", "B", "C"), default=("A", "B", "C"),
                     help="Modes to time during a performance sweep")
    cli.add_argument("--limit", type=int, default=0)
    cli.add_argument("--control-limit", type=int, default=0,
                     help="Limit predefined contextual review controls")
    cli.add_argument("--section", choices=("development", "panel", "all"), default="panel")
    cli.add_argument("--cases", nargs="+", help="Explicit frozen holdout IDs for a coverage extension")
    cli.add_argument("--output", type=Path, default=OUTPUT)
    cli.add_argument("--nice", type=int, default=0)
    cli.add_argument("--cold-cache", action="store_true",
                     help="Advise the OS to discard cached pages of the selected model before loading")
    args = cli.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    failed = False
    for key in args.models:
        label = f"{args.task}-{key}-t{args.threads}"
        if args.task == "quality" and args.section == "development":
            label += "-dev"
        path = args.output / (label + ".jsonl")
        print(label, flush=True)
        try:
            if args.cold_cache:
                for filename, _, _ in MODELS[key]["files"]:
                    with (model_dir(key) / filename).open("rb") as stream:
                        os.posix_fadvise(stream.fileno(), 0, 0, os.POSIX_FADV_DONTNEED)
            start = time.perf_counter()
            with provider(key, args.threads, args.output / "runtime" / (label + ".log"), nice=args.nice) as model:
                write_line(args.output / "sessions.jsonl", {
                    "label": label, "load_s": model.load_s, "model": MODELS[key], "platform": platform.platform(),
                    "pid": model.process.pid, "threads": model.threads, "offline": model.offline,
                    "cold_cache_advised": args.cold_cache, "nice": args.nice,
                    "cpu_affinity": sorted(os.sched_getaffinity(0)),
                    "temperature": 0, "seed": 42,
                    "model_file_versions": [f[2] for f in MODELS[key]["files"]],
                    "net_devices": sorted(Path(f"/proc/{model.process.pid}/net/dev").read_text().splitlines()[2:]),
                    "cache": str(CACHE), "context": getattr(model, "context", None),
                })
                if args.task == "smoke":
                    for case in load("development-v1.jsonl")[:2]:
                        result = model.analyze(request_for(case, 0))
                        write_line(path, dict(id=case["id"], **asdict(result)))
                else:
                    globals()[args.task](model, args, path)
            write_line(args.output / "lifecycle.jsonl", {"label": label, "exit_code": model.process.returncode,
                                                        "elapsed_s": time.perf_counter() - start,
                                                        "reaped": model.process.poll() is not None})
        except (OSError, RuntimeError, ValueError) as exc:
            failed = True
            print(f"{label}: {exc}", flush=True)
            write_line(args.output / "errors.jsonl", {"label": label, "error": str(exc)})
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
