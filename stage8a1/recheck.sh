set -eu
export QT_QPA_PLATFORM=wayland
for sample in repeated-1 repeated-2 repeated-3 unique-1; do
 date
 BLUE_BOOK_CORPUS=${sample%-*} .venv/bin/python tools/benchmark_stage6b_gui.py --child 100000 all --extended >stage8a1/perf/recheck-"$sample".json
done
date
