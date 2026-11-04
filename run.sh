#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

PYTHON="${PYTHON:-python3}"
VENV_DIR="$ROOT_DIR/.venv"

if ! command -v "$PYTHON" >/dev/null 2>&1; then
    echo "Error: Python 3 is required. Install Python and try again." >&2
    exit 1
fi

if [[ ! -x "$VENV_DIR/bin/python" ]]; then
    "$PYTHON" -m venv "$VENV_DIR"
fi

"$VENV_DIR/bin/python" -m pip install -r requirements.txt

if [[ -z "${API_PORT:-}" ]]; then
    API_PORT="$("$VENV_DIR/bin/python" -c '
import socket

for candidate in range(8000, 8100):
    with socket.socket() as sock:
        try:
            sock.bind(("127.0.0.1", candidate))
        except OSError:
            continue
        print(candidate)
        break
')"
fi

if [[ -z "$API_PORT" ]]; then
    echo "Error: No available port found between 8000 and 8099." >&2
    exit 1
fi

echo "Frontend: http://127.0.0.1:$API_PORT/login.html"
echo "API docs: http://127.0.0.1:$API_PORT/docs"
echo "Press Ctrl+C to stop the server."

exec "$VENV_DIR/bin/uvicorn" app.main:app --host 127.0.0.1 --port "$API_PORT"
