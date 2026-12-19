#!/bin/bash
set -eu
export PYTHONPATH=$PWD
mkdir -p stage8a/frozen/artifacts
ln -sfn ../../tests stage8a/frozen/tests
trap 'rm -f tests' EXIT
cd stage8a/frozen
for suite in commas punctuation grammar fiction fiction_natural stage6b; do
 "$PYTHONPATH/.venv/bin/python" "$PYTHONPATH/tools/evaluate_$suite.py" >"$suite.log"
done
"$PYTHONPATH/.venv/bin/python" -m tools.stage7a.baseline baseline.jsonl
