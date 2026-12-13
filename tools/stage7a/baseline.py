"""Evaluate unchanged deterministic profiles using the production interpreter."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path

from blue_book_engine import check
from blue_book_engine.editorial import built_in_profiles

from .dataset import load


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    profiles = {p.name: p.config() for p in built_in_profiles()}
    rows = load("holdout-v1.jsonl")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    temporary = args.output.with_suffix(".tmp")
    with temporary.open("w") as stream:
        for case in rows:
            found = check(case["text"], profiles[case["profile"]])
            print(json.dumps({"id": case["id"], "findings": [asdict(f) for f in found]},
                             ensure_ascii=False), file=stream, flush=True)
    temporary.replace(args.output)


if __name__ == "__main__":
    main()
