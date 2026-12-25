#!/usr/bin/env bash
# Starts the real game on a virtual screen, makes the release's debug world and visits the hub.
# Usage: scripts/gametest/client.sh <mod jar>, after install.sh client.
# Needs Xvfb, Mesa, and python3 with portablemc 4.4.1 and nbtlib.
source "$(dirname "$0")/common.sh"
prepare "$1"
cd "$GAME"
cp "$ROOT/scripts/gametest/visit_hub.js" kubejs/server_scripts/
mkdir -p kubejs/client_scripts; cp "$ROOT/scripts/gametest/tmp_reset.js" kubejs/client_scripts/
# Every release brings its own debug world: config/alekseysprestige/debug_worlds.json has to name this version.
want="$(grep '^mod_version=' "$ROOT/custom-mods/alekseysprestige/gradle.properties" | cut -d= -f2)"
got="$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["release"]["version"])' config/alekseysprestige/debug_worlds.json)"
[ "$want" = "$got" ] || fail "The release debug world is for $got, not $want. Update \"release\" in config/alekseysprestige/debug_worlds.json"
# Stand-in worlds, to check what making a debug world deletes: only "Debug old" may go.
python3 - <<'P'
import json, os, nbtlib
for folder, name, created in [('Debug old', 'Debug old', 1), ('Debug newer', 'Debug newer', 2),
                              ('Debug kept', 'Full playtest 2', 0), ('Full playtest', 'Full playtest', None)]:
    os.makedirs(f'saves/{folder}')
    data = nbtlib.Compound({'LevelName': nbtlib.String(name)})
    nbtlib.File({'Data': data}, gzipped=True).save(f'saves/{folder}/level.dat')
    if created is not None:
        with open(f'saves/{folder}/alekseys_debug.json', 'w') as marker:
            json.dump({'folder': folder, 'created': created, 'done': True}, marker)
P
printf '%s\n' onboardAccessibility:false narrator:0 renderDistance:6 simulationDistance:5 maxFps:30 \
  pauseOnLostFocus:false fullscreen:false tutorialStep:none joinedFirstServer:true version:3955 key_key.craftingtweaks.compress_one:key.keyboard.k:CONTROL key_key.craftingtweaks.compress_stack:key.keyboard.k key_key.craftingtweaks.compress_all:key.keyboard.k:SHIFT key_key.craftingtweaks.decompress_stack:key.keyboard.unknown key_key.craftingtweaks.decompress_all:key.keyboard.unknown key_key.craftingtweaks.refill_last_stack:key.keyboard.tab > options.txt
export DISPLAY=:99
Xvfb :99 -screen 0 1280x720x24 > /dev/null 2>&1 &
XVFB=$!
trap 'kill $XVFB 2>/dev/null || true' EXIT
sleep 3
python3 "$ROOT/scripts/gametest/launch.py" "$NEO" "$GAME" > "$LOG" 2>&1 &
PID=$!
wait_for 'Dev joined the game' 900 "the player is in the debug world"
wait_for 'Render thread.*\[CHAT\] Debug world ready' 180 "the debug world is set up"
# visit_hub.js does the rest. Chat lines are logged by the thread that draws, so they also show it isn't stuck.
wait_for 'Render thread.*\[CHAT\] gametest hub: ' 300 "the hub trip is over"
grep -q 'gametest hub: true' "$LOG" || fail "/hub did not take the player to the hub"
wait_for 'Render thread.*\[CHAT\] gametest end' 180 "the game still draws after a while in the hub"
alive "standing in the hub"
[ ! -e "saves/Debug old" ] || fail "The oldest debug world was not deleted"
for kept in "Debug newer" "Debug kept" "Full playtest"; do
  [ -e "saves/$kept/level.dat" ] || fail "Making a debug world deleted '$kept'"
done
echo "--- first launch"; grep -h -E 'RESET' logs/kubejs/client.log; grep -E 'default key|defaults to key' "$LOG" || true
kill $PID; sleep 20
rm -rf "saves/Debug"* logs/kubejs/client.log
python3 "$ROOT/scripts/gametest/launch.py" "$NEO" "$GAME" > "$LOG" 2>&1 &
PID=$!
wait_for 'Dev joined the game' 900 "the second start"
sleep 30
echo "--- second launch"; grep -h -E 'RESET' logs/kubejs/client.log; grep -E 'default key|defaults to key' "$LOG" || true
ls config/defaultoptions; grep -E '^key_key.craftingtweaks' options.txt
check_log
kill $PID 2>/dev/null || true
pass "the game started, made the debug world and drew the hub."
