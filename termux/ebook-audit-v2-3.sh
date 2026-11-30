#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail
ROOT="${CREATOR_HUB_ROOT:-$HOME/Gumroadhub}"
if [[ $# -lt 1 ]]; then echo "Usage: bash termux/ebook-audit-v2-3.sh /path/to/ebook-library [new-manifest.json]"; exit 2; fi
LIB="$1"; OUT="${2:-}"
[[ -d "$LIB" ]] || { echo 'Library directory not found'; exit 1; }
[[ -f "$ROOT/scripts/ebook_readonly_audit.py" ]] || { echo 'Audit script not found'; exit 1; }
if [[ -n "$OUT" ]]; then exec python "$ROOT/scripts/ebook_readonly_audit.py" "$LIB" --output "$OUT"; else exec python "$ROOT/scripts/ebook_readonly_audit.py" "$LIB"; fi