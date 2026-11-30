#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail
ROOT="${CREATOR_HUB_ROOT:-$HOME/Gumroadhub}"
PORT="${CREATOR_HUB_PORT:-8087}"
mkdir -p "$ROOT/backups"
if [[ ! -d "$ROOT" ]]; then echo "Repository path missing: $ROOT"; exit 1; fi
cd "$ROOT"
echo "Creator Hub v2.1 safe launcher"
echo "Root: $ROOT"
echo "Port: $PORT"
echo "This script does not git pull, overwrite files, or start Gumroad API access."
if command -v python >/dev/null 2>&1; then python -m http.server "$PORT" --bind 127.0.0.1
else echo "Python is required (pkg install python)."; exit 1; fi
