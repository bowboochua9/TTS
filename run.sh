#!/usr/bin/env bash
set -euo pipefail

PYTHON_VERSION="${PYTHON_VERSION:-3.10}"

if [ ! -d ".venv" ]; then
	uv venv --python "${PYTHON_VERSION}"
fi

if [ -f ".venv/bin/activate" ]; then
	# shellcheck disable=SC1090
	source .venv/bin/activate
else
	# shellcheck disable=SC1090
	source .venv/Scripts/activate
fi

python -m ensurepip --upgrade
python -m pip install --upgrade pip

pushd TTS >/dev/null
python -m pip install -e .
popd >/dev/null

python -m pip install -r requirements.txt
python -m pip install -e .

HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-8000}"

exec uvicorn app.main:app --reload --host "${HOST}" --port "${PORT}"
