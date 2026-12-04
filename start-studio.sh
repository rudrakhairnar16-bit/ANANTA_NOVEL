#!/usr/bin/env sh
set -eu
cd "$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
if command -v python3 >/dev/null 2>&1; then
  exec python3 -B character-portal/server.py --host 127.0.0.1 --port 8080 --author-keys 1500 --launch-file character-portal/.runtime/author-launch.json
elif command -v python >/dev/null 2>&1; then
  exec python -B character-portal/server.py --host 127.0.0.1 --port 8080 --author-keys 1500 --launch-file character-portal/.runtime/author-launch.json
else
  printf '%s\n' 'Python 3.10 or newer is required. Install Python, then run this launcher again.' >&2
  exit 1
fi
