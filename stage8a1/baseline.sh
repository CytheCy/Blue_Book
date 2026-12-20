# Reconstruct the uncommitted Stage 8A production files in a disposable tree.
set -eu
old=$(mktemp -d)
cp -r blue_book_engine blue_book "$old/"
for change in review engine desktop; do
 patch -s -R -d "$old" -p0 <stage8a1/$change.patch
done
(cd "$old"; sha256sum -c "$OLDPWD/stage8a1/bb-source")
if test "${1:-}" = --check; then exit 0; fi
mkdir -p "$old/tools"
cp tools/benchmark_stage6b_gui.py "$old/tools/"
QT_QPA_PLATFORM=wayland BLUE_BOOK_CORPUS=repeated .venv/bin/python "$old/tools/benchmark_stage6b_gui.py" --child 100000 all --extended >stage8a1/perf/base-repeated.json
