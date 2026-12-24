#!/usr/bin/env bash
# Downloads the pack as a player or a server would get it.
# Usage: scripts/gametest/install.sh <client|server>. Needs java 21, packwiz and curl.
source "$(dirname "$0")/common.sh"
mkdir -p "$GAME"; cd "$GAME"
(cd "$ROOT" && exec packwiz serve --port 8123) > /dev/null 2>&1 &
SERVE=$!
trap 'kill $SERVE 2>/dev/null || true' EXIT
for _ in $(seq 30); do curl -fs http://localhost:8123/pack.toml > /dev/null && break; sleep 1; done
# Fetched directly: the bootstrapper asks GitHub's API for it, which refuses shared runners.
base=https://github.com/packwiz
curl -fsSL --retry 5 -o bootstrap.jar $base/packwiz-installer-bootstrap/releases/latest/download/packwiz-installer-bootstrap.jar
curl -fsSL --retry 5 -o packwiz-installer.jar $base/packwiz-installer/releases/latest/download/packwiz-installer.jar
for try in 1 2 3 4; do
  java -jar bootstrap.jar -bootstrap-no-update -g -s "$1" http://localhost:8123/pack.toml && exit 0
  echo "Download failed, try $try of 4"; sleep $((try * 30))
done
echo "::error::The pack's mods could not be downloaded. This is often a mod site being down: re-run the job."
exit 1
