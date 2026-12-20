set -eu
export QT_QPA_PLATFORM=wayland
for mode in all general strict author commas grammar punctuation spelling; do
 for corpus in repeated unique; do
  file=stage8a1/perf/$mode-$corpus.json
  echo "$file"
  BLUE_BOOK_CORPUS=$corpus .venv/bin/python tools/benchmark_stage6b_gui.py --child 100000 "$mode" --extended >"$file"
 done
done
.venv/bin/python tools/probe_stage6_stability.py >stage8a1/perf/stability.json
