#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail
ROOT="${CREATOR_HUB_ROOT:-$HOME/Gumroadhub}"
PORT="${CREATOR_HUB_PORT:-8088}"
[[ -f "$ROOT/v2-2-dashboard.html" ]] || { echo 'Dashboard not found'; exit 1; }
command -v python >/dev/null || { echo 'Install Python with pkg install python'; exit 1; }
cd "$ROOT"
echo 'Local-only static serving; no Git, API, publishing, or file scanning.'
echo "Open http://127.0.0.1:$PORT/v2-2-dashboard.html"
exec python -m http.server "$PORT" --bind 127.0.0.1