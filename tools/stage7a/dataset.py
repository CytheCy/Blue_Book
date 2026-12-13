"""Assemble and verify the fixed Stage 7A development and holdout sets."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import random
import re

from blue_book_engine.regions import classify

from .install import HERE

DATA = HERE / "data"
LEGACY = HERE.parents[1] / "tests/corpus"
RULES = {
    "agreement": ("grammar.agreement",), "dangling": ("grammar.participle",),
    "parallel": ("grammar.parallel",), "confusables": ("grammar.their", "grammar.your", "grammar.then_than"),
    "complex": ("grammar.fused", "grammar.fragment"), "compound": ("commas.compound",),
    "splice": ("commas.splice",), "introductory": ("commas.intro_clause", "commas.intro_phrase"),
    "address": ("commas.address",), "coordinate": ("commas.adjectives",),
    "relative": ("commas.supplement",), "appositive": ("commas.appositive",),
    "parenthetical": ("commas.transition",), "optional": ("commas.serial", "commas.intro_phrase"),
    "dialogue": ("dialogue.beat_punctuation", "dialogue.tag_punctuation"),
    "filter": ("style.filter",), "passive": ("style.passive",),
    "qualifier": ("style.weasel", "style.intensifier"),
    "profile": ("dialogue.tags_interrupt", "dialogue.beats_before"),
}
VOCAB = ("Fem", "Crem", "Fab-all", "Humes", "Fertal", "Tray RB", "Nursery Colony")
SPECIAL_CATEGORY = {"dialogue": "dialogue", "profile": "dialogue", "passive": "style",
                    "qualifier": "style", "filter": "style"}


def protected(text, group, use_vocabulary=True):
    spans = []
    if group != "address":
        for region in classify(text).regions:
            if region.kind in ("dialogue", "quoted", "nested"):
                lo, hi = region.start, region.end
                while lo < hi and text[lo] in "“‘\"":
                    lo += 1
                while hi > lo and text[hi - 1] in "”’\".,!?—…":
                    hi -= 1
                if lo < hi:
                    spans.append((lo, hi))
    if use_vocabulary:
        for term in VOCAB:
            spans.extend(m.span() for m in re.finditer(r"(?<!\w)" + re.escape(term) + r"(?!\w)", text))
    return sorted(set(spans))


def authored(filename, prefix):
    for index, line in enumerate((DATA / filename).read_text().splitlines(), start=1):
        if not line or line.startswith("#"):
            continue
        group, label, text, anchor, fixes, preceding, following, note = line.split("|")
        text = text.replace(r"\n", "\n")
        start = None
        if anchor:
            starts = [m.start() for m in re.finditer(re.escape(anchor), text)]
            if len(starts) != 1:
                raise ValueError((index, group, anchor, text))
            start = starts[0]
        rules = RULES.get(group, ())
        category = SPECIAL_CATEGORY.get(group, "commas" if rules and rules[0].startswith("commas.") else "grammar")
        default = dict(id=f"{prefix}-{index:03d}", text=text, group=group, location=None,
                       fixes=fixes.split("~") if fixes else [], preceding=preceding, following=following,
                       note=note, protected=protected(text, group), guidance=rules, category=category,
                       source=f"Stage 7A original, {filename}:{index}", human_review="pending",
                       annotation="authored exact anchor with acceptable variants; agent editorial judgment")
        if start is not None:
            default["location"] = [start, start + len(anchor)]
        profiles = ("General Fiction", "Custom Author Profile") if label == "preference" or group in (
            "fiction_time", "safety", "dialogue", "filter", "qualifier", "passive") else ("General Fiction",)
        for profile in profiles:
            expected = "clean" if label == "preference" and profile == "General Fiction" else label
            yield dict(default, profile=profile, label=expected,
                       id=default["id"] + ("-author" if profile == "Custom Author Profile" else ""),
                       abstention_acceptable=expected in ("clean", "ambiguity", "preference"))


def legacy_rows():
    """Take a bounded, provenance-labelled subset of existing regression labels."""
    rng = random.Random(704)
    counts = {"comma-holdout-v1.json": 52, "punctuation-holdout-v1.json": 55,
              "grammar-holdout-v1.json": 68, "fiction-review-v2.json": 18}
    for name, limit in counts.items():
        rows = json.loads((LEGACY / name).read_text())["cases"]
        candidates = []
        for i, row in enumerate(rows):
            if name.startswith("grammar") and row.get("kind") != "challenge":
                continue
            if name.startswith("fiction") and row.get("evaluation_group", "").startswith("published"):
                continue
            if not 5 <= len(row["text"].split()) <= 125:
                continue
            candidates.append((i, row))
        rng.shuffle(candidates)
        for i, row in candidates[:limit]:
            labels = row["expected"]
            yield dict(id=f"regression-{name.removesuffix('.json')}-{i}", text=row["text"],
                       group="legacy-" + name.split("-")[0], label="legacy_labels",
                       expected_rules=labels, location=None, fixes=[], preceding="", following="",
                       note="Legacy rule annotations. Untargeted errors may be present.",
                       protected=protected(row["text"], "legacy"), guidance=[],
                       profile="General Fiction", category=None,
                       source=f"tests/corpus/{name}, case index {i}",
                       abstention_acceptable=not labels, human_review="pending",
                       annotation="Inherited exact rule IDs; no span or rewrite gold")


def published_rows():
    rng = random.Random(712)
    books = {"alice-gutenberg-11.txt": (11, "Lewis Carroll"),
             "pride-and-prejudice-gutenberg-1342.txt": (1342, "Jane Austen")}
    for filename, (number, author) in books.items():
        body = (LEGACY / filename).read_text().split("***", 2)[-1].split("*** END")[0]
        paragraphs = [" ".join(p.split()) for p in re.split(r"\n\s*\n", body)]
        candidates = [(i, t) for i, t in enumerate(paragraphs) if 22 <= len(t.split()) <= 110
                      and not t.startswith(("[", "CHAPTER")) and t[-1] in '.!?”']
        rng.shuffle(candidates)
        for i, text in candidates[:115]:
            yield dict(id=f"published-{number}-{i}", text=text, group="published", label="presumed_clean",
                       location=None, fixes=[], preceding="", following="", note="Historical voice and punctuation.",
                       protected=protected(text, "published"), guidance=[], category=None,
                       profile="General Fiction", source=f"{author}, US public domain, Gutenberg {number}, paragraph {i}",
                       source_url=f"https://www.gutenberg.org/ebooks/{number}",
                       abstention_acceptable=True, human_review="pending",
                       annotation="Published passage presumed acceptable; no case-level human adjudication")


def manifest(rows):
    return "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in rows).encode()


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def freeze():
    sources = json.loads((DATA / "sources.json").read_text())
    for filename, expected in sources.items():
        if digest((HERE.parents[1] / filename).read_bytes()) != expected:
            raise ValueError(f"Source corpus changed: {filename}")
    dev = list(authored("development.tsv", "dev"))
    primary = list(authored("author-v1.tsv", "original"))
    legacy = list(legacy_rows())
    published = list(published_rows())
    holdout = []
    seen = set()
    for row in (*primary, *legacy, *published):
        key = (row["text"], row["preceding"], row["following"], row["profile"])
        if key not in seen:
            holdout.append(row)
            seen.add(key)
    if {r["text"] for r in dev} & {r["text"] for r in holdout}:
        raise ValueError("Development/holdout text overlap")

    # A balanced common panel is fixed before inference. Additional runs use the entire authored set.
    buckets = defaultdict(list)
    for row in primary:
        if row["profile"] == "General Fiction":
            buckets[row["group"]].append(row)
    panel = [row["id"] for group in buckets.values() for row in group[:2]]
    panel.extend(row["id"] for row in primary if row["label"] == "preference")
    for index, items in enumerate((legacy, published)):
        panel.extend(row["id"] for row in items[::(22 if index else 19)]
                     if row["id"] in {r["id"] for r in holdout})
    files = {"development-v1.jsonl": manifest(dev), "holdout-v1.jsonl": manifest(holdout),
             "panel-v1.json": (json.dumps(panel, indent=2) + "\n").encode()}
    for name, blob in files.items():
        destination = DATA / name
        if destination.exists() and destination.read_bytes() != blob:
            raise ValueError("Frozen dataset differs. Use a new version.")
        destination.write_bytes(blob)
        (DATA / (name + ".sha256")).write_text(digest(blob) + "\n")
        print(name, len(blob.splitlines()), digest(blob))


def load(name):
    path = DATA / name
    blob = path.read_bytes()
    if digest(blob) != path.with_name(path.name + ".sha256").read_text().strip():
        raise ValueError(f"Frozen input hash mismatch: {path}")
    if name.endswith(".jsonl"):
        return [json.loads(line) for line in blob.splitlines()]
    return json.loads(blob)


if __name__ == "__main__":
    freeze()
