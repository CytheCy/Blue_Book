#!/bin/bash
set -eu
export QT_QPA_PLATFORM=wayland
mkdir -p stage8a/acceptance
for mode in all grammar; do
 for corpus in repeated unique; do
  export BLUE_BOOK_CORPUS=$corpus
  .venv/bin/python tools/benchmark_stage6b_gui.py --child 100000 "$mode" --extended >stage8a/acceptance/$mode-$corpus.json
 done
done
