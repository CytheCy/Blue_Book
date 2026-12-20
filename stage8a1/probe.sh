set -eu
old=$(mktemp -d)
cp -r blue_book_engine "$old/"
for change in review engine; do patch -s -R -d "$old" -p0 <stage8a1/$change.patch; done
PYTHONPATH="$old" .venv/bin/python stage8a1/timing_probe.py >stage8a1/perf/old-cached.json
PYTHONPATH=. .venv/bin/python stage8a1/timing_probe.py >stage8a1/perf/new-cached.json
