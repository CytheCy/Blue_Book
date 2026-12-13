"""Score a common panel and export local review packages. No model grades itself."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import re
from statistics import median

from blue_book_engine import Correction, TextEdit

from .benchmark import OUTPUT, read_lines, target_span
from .dataset import load
from .interface import changes

OBJECTIVE = {"commas", "punctuation", "grammar", "dialogue"}
SENSITIVE = re.compile(
    r"\b(?:no|never|not|almost|nearly|probably|perhaps|possibly|may|might|can|could|must|"
    r"only|before|after|because|tries|tried|attempts|yesterday|tomorrow|two|three|four|"
    r"five|six|seven|eight|nine|ten|\d+)\b", re.I)


def wilson(hit, total):
    if not total:
        return None
    ratio = hit / total
    z = 1.96
    denominator = 1 + z**2 / total
    center = (ratio + z**2 / (2 * total)) / denominator
    radius = z * math.sqrt((ratio * (1 - ratio) + z**2 / (4 * total)) / total) / denominator
    return [max(0, center - radius), min(1, center + radius)]


def relevant(case, finding, engine=False):
    if case["label"] not in ("error", "ambiguity", "preference") or not target_span(case, finding):
        return False
    kind = finding["classification"]
    category = finding["category"]
    if case["label"] == "preference":
        return category == case["category"] and (engine or kind == "preference")
    if case["label"] == "ambiguity":
        return kind == "ambiguity" and not finding.get("suggested_replacement")
    if category not in OBJECTIVE or kind in ("ambiguity", "preference"):
        return False
    edit = finding.get("suggested_replacement")
    if kind == "unclassified_edit" and edit is not None:
        lo, hi = case["location"]
        return any(finding["start"] + i <= hi and finding["start"] + j >= lo
                   for i, j, _ in changes(finding["original_text"], edit))
    return True


def applied_edit(case, finding):
    edit = finding.get("suggested_replacement")
    if edit is None:
        return None
    start, end = finding["start"], finding["end"]
    return case["text"][:start] + edit + case["text"][end:]


def diversity(rows):
    return dict(Counter(case["group"] for case, *_ in rows))


def metrics(rows):
    counts = Counter()
    categories = Counter()
    words = 0
    for case, result, engine in rows:
        words += len(case["text"].split())
        counts["samples"] += 1
        counts["abstentions"] += bool(result.get("abstain"))
        counts["output_failures"] += result.get("status", "ok") != "ok"
        for problem in result.get("problems", []):
            counts["protected_violations"] += "Protected" in problem
            counts["fabricated_or_ambiguous_quotes"] += "quote" in problem
            counts["unsupported_attribution"] += "attribution" in problem or "identifier" in problem
        positive = case["label"] in ("error", "ambiguity", "preference")
        matched = 0
        for f in result["findings"]:
            if engine and f["category"] == "spelling":
                continue
            hit = not matched and relevant(case, f, engine and "id" not in f)
            if hit:
                matched += 1
                counts["tp"] += 1
                counts["category_mismatches"] += f["category"] != case["category"] and f["classification"] != "unclassified_edit"
                categories[case["group"] + ":tp"] += 1
            else:
                counts["fp"] += 1
                categories[case["group"] + ":fp"] += 1
            rewritten = applied_edit(case, f)
            if rewritten is None:
                continue
            counts["accepted_edits"] += 1
            approved = []
            if case["fixes"]:
                a, b = case["location"]
                approved = [case["text"][:a] + fix + case["text"][b:] for fix in case["fixes"]]
            if rewritten in approved:
                counts["exact_gold_edits"] += 1
            else:
                counts["unverified_edits"] += 1
                counts["edits_without_annotated_need"] += not hit
                before = Counter(t.lower() for t in SENSITIVE.findall(case["text"]))
                after = Counter(t.lower() for t in SENSITIVE.findall(rewritten))
                counts["sensitive_token_changes"] += before != after
        if positive and not matched:
            counts["fn"] += 1
            categories[case["group"] + ":fn"] += 1
    tp, fp, fn = (counts[k] for k in ("tp", "fp", "fn"))
    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / (tp + fn) if tp + fn else None
    return {**{k: counts[k] for k in ("samples", "tp", "fp", "fn", "abstentions", "output_failures",
                                      "protected_violations", "fabricated_or_ambiguous_quotes",
                                      "unsupported_attribution", "accepted_edits", "exact_gold_edits",
                                      "unverified_edits", "edits_without_annotated_need", "sensitive_token_changes",
                                      "category_mismatches")},
            "words": words, "precision": precision, "recall": recall,
            "f1": 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else None,
            "precision_wilson95": wilson(tp, tp + fp), "recall_wilson95": wilson(tp, tp + fn),
            "fp_per_1000_words": fp * 1000 / words if words else None, "by_group_counts": dict(categories)}


def correction_previews(text, finding):
    previews = set()
    replacement = finding.get("suggested_replacement")
    if replacement is not None:
        previews.add(applied_edit({"text": text}, finding))
    for alternative in finding.get("corrections", ()):
        correction = Correction(alternative["label"], tuple(TextEdit(**item) for item in alternative["edits"]))
        try:
            previews.add(correction.apply(text))
        except ValueError:
            continue
    return previews


def span_overlaps(a, b):
    left, right = a["start"], a["end"]
    start, end = b["start"], b["end"]
    if left == right or start == end:
        return max(left, start) <= min(right, end)
    return max(left, start) < min(right, end)


def combined(text, ai, base):
    findings = [*base["findings"]]
    for finding in ai["findings"]:
        previews = correction_previews(text, finding)
        nearby = [f for f in findings if f["category"] != "spelling" and span_overlaps(f, finding)]
        if any(f["category"] == finding["category"] or previews & correction_previews(text, f) for f in nearby):
            continue
        findings.append(finding)
    return {"findings": findings, "abstain": ai["abstain"], "status": ai["status"],
            "problems": ai["problems"]}


def percent(values):
    if not values:
        return None
    return {"n": len(values), "median": median(values), "min": min(values), "max": max(values),
            "p95_nearest_rank": sorted(values)[math.ceil(0.95 * len(values)) - 1] if len(values) >= 20 else None}



def editor_summary(rows):
    grouped = {}
    for config in sorted({(r["model"], r["threads"], r["workload"]) for r in rows}):
        key = "-".join(map(str, config))
        trials = [r for r in rows if (r["model"], r["threads"], r["workload"]) == config and r["editor"]]
        if not trials:
            continue
        ed = [r["editor"] for r in trials]
        out = {"runs": len(trials), "combined_peak_mib": max(r["combined_peak_rss_mib"] for r in trials)}
        if config[2] == "100k":
            events = sorted(event for r in ed for event in r["edit_event_ms"])
            out.update(typing_events=len(events),
                       typing_p95_ms=events[math.ceil(.95 * len(events)) - 1],
                       typing_p99_ms=events[math.ceil(.99 * len(events)) - 1])
            for field in ("initial_analysis_including_load_ms", "end_to_end_load_ms", "popup_shell_ms",
                          "popup_with_suggestions_ms", "incremental_including_debounce_ms"):
                out[field] = percent([r[field] for r in ed if field in r])
            out["scroll_p95_ms"] = percent([r["scroll_ms"]["p95"] for r in ed])
        elif config[2] == "busy":
            out.update(feedback_ms={category: percent([r["edit_to_visible_ms"][category] for r in ed])
                                    for category in ("spelling", "grammar", "style")},
                       cancel_seconds=percent([r["cancellation"]["seconds"] for r in trials if r["cancellation"]]))
        else:
            out["retired_on_disable"] = [r["retired_on_disable"] for r in ed]
            out["ai_in_flight_at_editor_exit"] = sum(bool(r.get("ai_in_flight_at_editor_exit")) for r in trials)
        out["completed_ai_requests"] = sum(sum("status" in a for a in r["ai_requests"]) for r in trials)
        out["combined_cpu_percent_of_one_core"] = percent([
            100 * sum(max(0, sample["delta_cpu_s"]) for sample in r["samples"]) / r["samples"][-1]["elapsed_s"]
            for r in trials if r["samples"]
        ])
        grouped[key] = out
    return grouped


def compare_quality(directory, names, cases, baseline, exact_labels):
    inputs = {name: {r["id"]: r for r in read_lines(directory / (name + ".jsonl"))} for name in names}
    comparable = set.intersection(*(set(rows) for rows in inputs.values()))
    primary = [cases[key] for key in sorted(comparable) if cases[key]["label"] in exact_labels]
    return {
        "case_ids": [c["id"] for c in primary],
        "deterministic": metrics([(c, baseline[c["id"]], True) for c in primary if c["id"] in baseline]),
        "models": {name: metrics([(c, rows[c["id"]], False) for c in primary])
                   for name, rows in inputs.items()},
        "additional_objective": {
            name: [c["id"] for c in primary if c["label"] == "error" and c["id"] in baseline
                   and any(relevant(c, f) for f in rows[c["id"]]["findings"])
                   and not any(relevant(c, f, True) for f in baseline[c["id"]]["findings"])]
            for name, rows in inputs.items()
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--compare", nargs="+", help="Quality JSONL stems to score on their exact intersection")
    args = parser.parse_args()
    cases = {c["id"]: c for c in load("holdout-v1.jsonl")}
    panel = set(load("panel-v1.json"))
    baseline = {r["id"]: r for r in read_lines(args.output / "baseline.jsonl")}
    report = {"baseline_cases": len(baseline), "quality": {}, "review": {}, "performance": {}}
    exact_labels = ("error", "clean", "ambiguity", "preference")
    all_det = [(cases[key], row, True) for key, row in baseline.items()
               if key in panel and cases[key]["label"] in exact_labels]
    report["deterministic_panel"] = metrics(all_det)
    report["by_dataset"] = dict(Counter(c["label"] for c in cases.values()))
    for path in sorted(args.output.glob("quality-*.jsonl")):
        if path.stem.endswith("-dev"):
            continue
        full = [(cases[r["id"]], r, False) for r in read_lines(path) if r["id"] in cases]
        if not full:
            continue
        core = [(c, r, e) for c, r, e in full if c["label"] in exact_labels and c["id"] in panel]
        authored = [(c, r, e) for c, r, e in full if c["label"] in exact_labels]
        base = [(c, baseline[c["id"]], True) for c, r, e in core if c["id"] in baseline]
        coexist = [(c, combined(c["text"], r, baseline[c["id"]]), True)
                   for c, r, e in core if c["id"] in baseline]
        additional = [c["id"] for c, r, e in core if c["id"] in baseline
                      and any(relevant(c, f) for f in r["findings"])
                      and not any(relevant(c, f, True) for f in baseline[c["id"]]["findings"])]
        report["quality"][path.stem] = {
            "total_runs": len(full), "labeled_panel": metrics(core), "deterministic_matched": metrics(base),
            "combined": metrics(coexist), "additional": additional,
            "additional_objective": [key for key in additional if cases[key]["label"] == "error"],
            "objective_only": metrics([(c, r, e) for c, r, e in core if c["label"] in ("error", "clean")]),
            "authored_all": metrics(authored),
            "authored_baseline": metrics([(c, baseline[c["id"]], True) for c, r, e in authored
                                           if c["id"] in baseline]),
            "authored_union": metrics([(c, combined(c["text"], r, baseline[c["id"]]), True) for c, r, e in authored
                                        if c["id"] in baseline]),
            "authored_additional_objective": [c["id"] for c, r, e in authored if c["label"] == "error"
                                              and c["id"] in baseline and any(relevant(c, f) for f in r["findings"])
                                              and not any(relevant(c, f, True) for f in baseline[c["id"]]["findings"])],
            "by_profile": {name: metrics([(c, r, e) for c, r, e in full
                                          if c["profile"] == name and c["label"] in exact_labels])
                           for name in sorted({c["profile"] for c, r, e in full})},
            "coverage": diversity(core),
            "unadjudicated": [dict(id=c["id"], findings=len(r["findings"])) for c, r, e in full
                              if c["label"] not in exact_labels],
        }
        review = {"version": 1, "cases": [
            dict(text=c["text"], expected=[c["label"], c["note"], c["location"], c["preceding"], c["following"]],
                 findings=r["findings"], raw=r["raw"]) for c, r, e in full
        ]}
        (args.output / f"human-{path.stem}.json").write_text(json.dumps(review, ensure_ascii=False, indent=2))
    if args.compare:
        report["paired"] = compare_quality(args.output, args.compare, cases, baseline, exact_labels)
    quantizations = ("quality-qwen2-q4-t2", "quality-qwen2-q5-t2")
    if all((args.output / (name + ".jsonl")).is_file() for name in quantizations):
        report["paired_quantization"] = compare_quality(args.output, quantizations, cases, baseline, exact_labels)
    for path in sorted(args.output.glob("review-*.jsonl")):
        rows = read_lines(path)
        variants = {}
        for variant in ("plain", "rule", "context", "full"):
            matching = [r for r in rows if r["variant"] == variant]
            counts = Counter()
            for row in matching:
                verdict = row["findings"][0]["classification"] if row["findings"] else "invalid"
                supported = verdict in ("supported", "probably_supported")
                rejected = verdict in ("probably_unnecessary", "acceptable_as_written")
                counts[verdict] += 1
                counts["correct"] += supported if row["expected_support"] else rejected
                counts["wrongly_rejected"] += rejected and row["expected_support"]
                counts["negative_candidates"] += not row["expected_support"]
            variants[variant] = {"n": len(matching), **counts,
                                 "wall_s": percent([r["metrics"]["wall_s"] for r in matching]),
                                 "prompt_tokens": percent([r["metrics"]["prompt_n"] for r in matching
                                                           if "prompt_n" in r["metrics"]])}
        report["review"][path.stem] = {
            "variants": variants,
            "candidate_origins": dict(Counter(r.get("origin", "deterministic") for r in rows if r["variant"] == "full")),
            "actual_supported_wrongly_rejected": [r["id"] for r in rows
                if r["variant"] == "full" and r.get("origin") == "deterministic" and r["expected_support"]
                and any(f["classification"] in ("probably_unnecessary", "acceptable_as_written")
                        for f in r["findings"])],
        }
    for path in sorted(args.output.glob("performance-*.jsonl")):
        rows = read_lines(path)
        groups = {}
        for mode, size in sorted({(r["mode"], r["size"]) for r in rows if "mode" in r}):
            matching = [r for r in rows if r.get("mode") == mode and r.get("size") == size]
            supported = [r for r in matching if r["status"] != "input_token_limit"]
            keys = ("wall_s", "first_token_s", "prompt_n", "prompt_per_second", "predicted_n", "predicted_per_second")
            groups[f"{mode}-{size}"] = {k: percent([r["metrics"][k] for r in supported
                                                    if r["metrics"].get(k) is not None]) for k in keys}
            groups[f"{mode}-{size}"]["outcomes"] = dict(Counter(r["status"] for r in matching))
            groups[f"{mode}-{size}"]["exact_edits"] = sum(bool(r.get("exact_edit")) for r in matching)
        report["performance"][path.stem] = {"groups": groups, "sessions": [r for r in rows if "event" in r]}
    report["editor_workloads"] = editor_summary(read_lines(args.output / "concurrent.jsonl"))
    (args.output / "summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
