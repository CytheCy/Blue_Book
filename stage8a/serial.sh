#!/bin/bash
set -eu
export QT_QPA_PLATFORM=wayland BLUE_BOOK_CORPUS=repeated
mkdir -p stage8a/serial
for n in 1 2 3; do
 .venv/bin/python tools/benchmark_stage6b_gui.py --child 100000 all --extended >stage8a/serial/all-repeated-$n.json
done
