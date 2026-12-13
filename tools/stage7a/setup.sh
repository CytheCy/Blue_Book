#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
stage7a_cache="${BLUE_BOOK_STAGE7A_CACHE:-${XDG_CACHE_HOME:-$HOME/.cache}/blue-book/stage7a}"
stage7a_python="${BLUE_BOOK_STAGE7A_PYTHON:-python3.12}"
case "$(realpath -m "$stage7a_cache")/" in
  "$(pwd -P)/"*) printf '%s\n' 'Use a model cache outside the checkout.' >&2; exit 1 ;;
esac
if [[ ! -x "$stage7a_cache/venv/bin/python" ]]; then
  uv venv --python "$stage7a_python" "$stage7a_cache/venv"
fi
uv pip sync --python "$stage7a_cache/venv/bin/python" tools/stage7a/requirements.lock
"$stage7a_cache/venv/bin/python" -m tools.stage7a.install "$@"
