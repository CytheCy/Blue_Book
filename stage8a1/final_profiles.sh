set -eu
export QT_QPA_PLATFORM=wayland
for mode in general strict author; do
 for corpus in repeated unique; do
  if [[ $mode == author && $corpus == unique ]]; then continue; fi
  echo "$mode-$corpus"
  BLUE_BOOK_CORPUS=$corpus .venv/bin/python tools/benchmark_stage6b_gui.py --child 100000 "$mode" --extended >stage8a1/perf/final-"$mode"-"$corpus".json
 done
done
