set -eu
export PYTHONPATH=$PWD
mkdir -p stage8a1/replay/frozen/artifacts
cd stage8a1/replay/frozen
ln -sfn ../../../tests tests
trap 'unlink tests' EXIT
for suite in commas punctuation grammar fiction fiction_natural stage6b; do
 "$PYTHONPATH/.venv/bin/python" "$PYTHONPATH/tools/evaluate_$suite.py" >"$suite.log"
done
mkdir -p records
cp artifacts/*.json records/
