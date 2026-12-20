set -eu
py=.venv/bin/python
sha256sum -c stage8a/*.sha256 stage8a1/v1.sha256
old=$(mktemp -d)
cp -r blue_book_engine "$old/"
patch -s -R -d "$old" -p0 <stage8a1/review.patch
first=$(mktemp -d)
cp -r "$old/blue_book_engine" "$first/"
patch -s -R -d "$old" -p0 <stage8a1/engine.patch
(cd "$old"; grep '  blue_book_engine/' "$OLDPWD/stage8a1/bb-source" | sha256sum -c -)
# Keep a preexisting first run intact. Reproduce from a fresh output directory.
if ! test -f stage8a1/replay/before-unseen.jsonl; then
 PYTHONPATH="$old:$PWD" "$py" stage8a1/evaluate.py before unseen
fi
export PYTHONPATH=$PWD:$PWD/tests
if ! test -f stage8a1/replay/after-unseen.jsonl; then
 PYTHONPATH="$first:$PWD" "$py" stage8a1/evaluate.py after unseen
fi
sha256sum -c stage8a1/first.sha256
"$py" stage8a1/evaluate.py replay unseen
"$py" stage8a1/evaluate.py after independent fixture fixture-configured holdout reserve final archive
"$py" stage8a1/results.py
bash stage8a1/legacy.sh
bash stage8a1/verify.sh
