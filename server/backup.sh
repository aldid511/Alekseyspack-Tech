#!/usr/bin/env bash
# Backs up the world while the server runs (or when it is stopped). Usage: server/backup.sh [server.env]
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ENV_FILE="${1:-$HERE/server.env}"
# shellcheck disable=SC1090
source "$ENV_FILE"

rcon() { python3 "$HERE/rcon.py" "$SERVER_DIR" "$@"; }
world="$(grep '^level-name=' "$SERVER_DIR/server.properties" | cut -d= -f2)"

running=0
if rcon "save-off" >/dev/null 2>&1; then
  running=1
  trap 'rcon "save-on" >/dev/null' EXIT
  rcon "save-all flush" >/dev/null
fi

mkdir -p "$BACKUP_DIR"
out="$BACKUP_DIR/world-$(date +%Y%m%d-%H%M%S).tar.gz"
files=("$world")
for f in server.properties whitelist.json ops.json banned-players.json; do
  [ -f "$SERVER_DIR/$f" ] && files+=("$f")
done
tar -czf "$out.part" -C "$SERVER_DIR" "${files[@]}"
mv "$out.part" "$out"
echo "Saved $out (server running: $running)"

# Keep the newest BACKUP_KEEP.
ls -1t "$BACKUP_DIR"/world-*.tar.gz | tail -n +"$((BACKUP_KEEP + 1))" | xargs -r rm --
