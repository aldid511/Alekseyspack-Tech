#!/usr/bin/env bash
# Updates the pack to PACK_REF, installs the cosmetics datapack and runs the server in the foreground.
# Usage: server/start.sh [server.env]. SKIP_UPDATE=1 starts without updating.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ENV_FILE="${1:-$HERE/server.env}"
# shellcheck disable=SC1090
source "$ENV_FILE"
cd "$SERVER_DIR"

if [ -z "${SKIP_UPDATE:-}" ]; then
  java -jar packwiz-installer-bootstrap.jar -g -s server \
    "https://raw.githubusercontent.com/aldid511/Alekseyspack-Tech/$PACK_REF/pack.toml"
fi

world="$(grep '^level-name=' server.properties | cut -d= -f2)"
rm -rf "$world/datapacks/alekseyspack_cosmetics"
mkdir -p "$world/datapacks"
cp -r "$HERE/datapack/alekseyspack_cosmetics" "$world/datapacks/"

neo="$(ls libraries/net/neoforged/neoforge | sort -V | tail -1)"
printf '%s\n' "-Xms$MEMORY" "-Xmx$MEMORY" -XX:+UseZGC -XX:+ZGenerational -XX:+AlwaysPreTouch > user_jvm_args.txt
exec java @user_jvm_args.txt "@libraries/net/neoforged/neoforge/$neo/unix_args.txt" nogui
