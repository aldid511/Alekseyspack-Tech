#!/usr/bin/env bash
# Starts the pack on a new dedicated server world and stops it again.
# Usage: scripts/gametest/server.sh <mod jar>, after install.sh server.
source "$(dirname "$0")/common.sh"
prepare "$1"
cd "$GAME"
cp "$ROOT"/scripts/gametest/{check_recipes,check_quests}.js kubejs/server_scripts/
cp "$ROOT/scripts/gametest/quest_path.json" kubejs/
curl -fsSL --retry 5 -o installer.jar "https://maven.neoforged.net/releases/net/neoforged/neoforge/$NEO/neoforge-$NEO-installer.jar"
java -jar installer.jar --installServer > installer.log 2>&1 || { tail -50 installer.log; exit 1; }
rm -rf saves world
echo "eula=true" > eula.txt
echo "-Xmx8G" > user_jvm_args.txt
printf 'level-name=world\nlevel-type=skyblockbuilder\\:skyblock\nonline-mode=false\n' > server.properties
rm -f console; mkfifo console; exec 3<>console
./run.sh nogui < console > "$LOG" 2>&1 &
PID=$!
wait_for 'DedicatedServer\]: Done \(' 600 "the server is up"
sleep 30
alive "running for 30 seconds"
echo stop >&3
for _ in $(seq 90); do kill -0 $PID 2>/dev/null || break; sleep 1; done
if kill -0 $PID 2>/dev/null; then fail "The server did not stop within 90 seconds"; fi
if compgen -G "crash-reports/*.txt" > /dev/null; then fail "The server crashed while stopping"; fi
grep -q 'All dimensions are saved' "$LOG" || fail "The server stopped without saving the world"
grep -qE 'Compressed sieve recipes moved to 9 sifts: [1-9][0-9]{2}' "$LOG" || fail "The compressed sieve recipes were not moved to 9 sifts"
check_log
grep -qE 'Any variant: [1-9][0-9]* recipes' "$LOG" || fail "The any-variant recipes were not changed"
grep -q 'gametest porcelain: true' "$LOG" || fail "The wooden cobblestone generator does not take porcelain buckets"
grep 'gametest quests' "$LOG" || true
grep -q 'gametest quests: done, 0 problems' "$LOG" || fail "The story path or a Proof in the quest book does not work"
pass "the server started, ran, saved and stopped."
