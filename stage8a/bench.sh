#!/bin/bash
set -eu
export QT_QPA_PLATFORM=wayland
mkdir -p stage8a/perf
for mode in all general strict author commas grammar punctuation dialogue style spelling; do
 for corpus in repeated unique; do
  export BLUE_BOOK_CORPUS=$corpus
  file=stage8a/perf/$mode-$corpus.json
  .venv/bin/python tools/benchmark_stage6b_gui.py --child 100000 "$mode" --extended >"$file"
 done
done
for probe in engine busy paste; do
 .venv/bin/python tools/probe_stage6c.py "$probe" >stage8a/perf/$probe.json
done
