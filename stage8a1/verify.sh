set -eu
export PYTHONPATH=$PWD:$PWD/tests
py=.venv/bin/python
work=$(mktemp -d)
cp stage8a/{controls,verify}.py "$work"
for name in holdout reserve final independent; do
 ln -s "$PWD/stage8a/$name.jsonl" "$work/"
done
ln -s "$PWD/stage8a/original.txt" "$PWD/stage8a1/unseen.jsonl" "$work/"
ln -s "$PWD"/stage8a1/replay/after-*.jsonl "$work/"
sed -i "s/'final','independent'/'final','independent','unseen','fixture-configured'/;s/data=='fixture'/data.startswith('fixture')/" "$work/verify.py"
"$py" "$work/controls.py"
QT_QPA_PLATFORM=offscreen "$py" "$work/verify.py"
cp "$work"/{controls,verification}.json stage8a1/replay/
