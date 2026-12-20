set -eu
sha256sum -c stage8a1/confirmation.sha256
old=$(mktemp -d)
cp -r blue_book_engine "$old/"
for change in review engine; do patch -s -R -d "$old" -p0 <stage8a1/$change.patch; done
if ! test -e stage8a1/replay/before-confirmation.jsonl; then
 PYTHONPATH="$old:$PWD" .venv/bin/python stage8a1/evaluate.py before confirmation
fi
if ! test -e stage8a1/replay/after-confirmation.jsonl; then
 PYTHONPATH=. .venv/bin/python stage8a1/evaluate.py after confirmation
fi
PYTHONPATH=stage8a1:. .venv/bin/python - <<'PY'
from results import audit,out
with (out/'confirmation-review.jsonl').open('w') as f:audit('confirmation',f)
PY
