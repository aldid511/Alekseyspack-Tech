#!/usr/bin/env bash
# Starts the real game on a virtual screen, opens the test world and visits the hub.
# Usage: scripts/bootcheck/client.sh <mod jar>, after install.sh client.
# Needs Xvfb, Mesa, and python3 with portablemc 4.4.1 and nbtlib.
source "$(dirname "$0")/common.sh"
prepare "$1"
cd "$GAME"
# Otherwise a warning about experimental settings waits for a click.
python3 - <<'P'
import nbtlib
f = nbtlib.load('saves/TechTest/level.dat')
f['Data']['confirmedExperimentalSettings'] = nbtlib.Byte(1)
f.save()
P
printf '%s\n' onboardAccessibility:false narrator:0 renderDistance:6 simulationDistance:5 maxFps:30 \
  pauseOnLostFocus:false fullscreen:false tutorialStep:none joinedFirstServer:true > options.txt
export DISPLAY=:99
Xvfb :99 -screen 0 1280x720x24 > /dev/null 2>&1 &
XVFB=$!
trap 'kill $XVFB 2>/dev/null || true' EXIT
sleep 3
python3 "$ROOT/scripts/bootcheck/launch.py" "$NEO" "$GAME" > "$LOG" 2>&1 &
PID=$!
wait_for 'Dev joined the game' 900 "the player is in the test world"
mkdir -p /tmp/res; for i in $(seq 400); do
  for n in gate question window; do [ -f /tmp/res/$n.jpg ] || { grep -q "SHOT $n" "$LOG" && { sleep 1; import -window root -quality 80 /tmp/res/$n.jpg; }; }; done
  grep -q '] DONE' "$LOG" && break; kill -0 $PID || break; sleep 1; done
grep BOOTTEST "$LOG" | cut -c1-900 > /tmp/res/client.txt || true
grep -E 'Exception|^\s+at dev' "$LOG" | tail -40 > /tmp/res/client-errors.txt || true
kill $PID; exit 0
