#!/usr/bin/env bash
# Starts the real game on a virtual screen, opens the test world and visits the hub.
# Usage: scripts/gametest/client.sh <mod jar>, after install.sh client.
# Needs Xvfb, xdotool, Mesa, and python3 with portablemc 4.4.1 and nbtlib.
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
python3 "$ROOT/scripts/gametest/launch.py" "$NEO" "$GAME" > "$LOG" 2>&1 &
PID=$!
wait_for 'Dev joined the game' 900 "the player is in the test world"
sleep 45   # the world is still drawing its first frames
alive "standing in the test world"

say() { xdotool key t; sleep 2; xdotool type --delay 60 "$1"; sleep 1; xdotool key Return; sleep 2; }
say "/hub"
sleep 30
alive "drawing the hub"
# Only answers if the player is really there. The hub is around 0 131 -19933.
say "/execute positioned 0 131 -19933 if entity @s[distance=..150] run say gametest hub"
wait_for '\[Dev\] gametest hub' 60 "the player is in the hub"
sleep 20
say "/say gametest end"
wait_for '\[Dev\] gametest end' 60 "the game still answers after a while in the hub"
alive "standing in the hub"
check_log
kill $PID 2>/dev/null || true
pass "the game started, opened the test world and drew the hub."
