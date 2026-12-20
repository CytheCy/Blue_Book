#!/bin/bash
set -eu
export QT_QPA_PLATFORM=wayland
mkdir -p stage8a/confirm
for mode in all dialogue style; do
 for corpus in repeated unique; do
  export BLUE_BOOK_CORPUS=$corpus
  runs=1
  if [[ "$mode" == all && "$corpus" == repeated ]]; then runs=3; fi
  for ((n=1;n<=runs;n++)); do
   .venv/bin/python tools/benchmark_stage6b_gui.py --child 100000 "$mode" --extended >stage8a/confirm/$mode-$corpus-$n.json
  done
 done
done
