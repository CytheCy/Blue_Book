set -eu
old=$(mktemp -d)
cp -r blue_book_engine "$old/"
patch -s -R -d "$old" -p0 <stage8a1/review.patch
patch -s -R -d "$old" -p0 <stage8a1/engine.patch
(cd "$old"; grep '  blue_book_engine/' "$OLDPWD/stage8a1/bb-source" | sha256sum -c -)
py=.venv/bin/python
PYTHONPATH="$old" "$py" stage8a1/spellbench.py base dev
PYTHONPATH=. "$py" stage8a1/spellbench.py ranked dev
PYTHONPATH="$old" "$py" stage8a1/spellbench.py base test
PYTHONPATH=. "$py" stage8a1/spellbench.py ranked test
# Remove only Stage 8A's spacing special case in this disposable adapter.
sed -i '/if word in (.*alot/,/return tuple(dict.fromkeys/d' "$old/blue_book_engine/dictionary.py"
PYTHONPATH="$old" "$py" stage8a1/spellbench.py native dev test
