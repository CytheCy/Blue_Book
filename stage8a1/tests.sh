set -eu
for platform in offscreen wayland; do
 QT_QPA_PLATFORM=$platform .venv/bin/python -m pytest -q >stage8a1/$platform.log 2>&1
 tail -10 stage8a1/$platform.log
done
