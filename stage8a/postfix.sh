#!/bin/bash
set -eu
export QT_QPA_PLATFORM=wayland
mkdir -p stage8a/postfix
for corpus in repeated unique; do
 export BLUE_BOOK_CORPUS=$corpus
 .venv/bin/python tools/benchmark_stage6b_gui.py --child 100000 all --extended >stage8a/postfix/all-$corpus-1.json
done
