#!/bin/bash
set -eu
export QT_QPA_PLATFORM=wayland
mkdir -p stage8a/replay
for mode in all general strict author commas; do
 for corpus in repeated unique; do
  export BLUE_BOOK_CORPUS=$corpus
  .venv/bin/python tools/benchmark_stage6b_gui.py --child 100000 "$mode" --extended >stage8a/replay/$mode-$corpus.json
 done
done
