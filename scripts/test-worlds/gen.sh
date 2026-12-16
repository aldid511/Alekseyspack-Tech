#!/usr/bin/env bash
# Generates the Tech pack's ready-made test world (TechTest) by running the pack on a headless NeoForge server,
# so the world is built by Skyblock Builder's own worldgen. Usage: scripts/test-worlds/gen.sh <out-dir>
# Needs: java 21, packwiz on PATH, python3 with nbtlib, curl.
set -euo pipefail
OUT="$(realpath -m "${1:-out}")"
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
FOLDER="TechTest"
NAME="Tech Test"
LEVEL_TYPE="skyblockbuilder:skyblock"

NEO="$(grep '^neoforge' "$ROOT/pack.toml" | cut -d'"' -f2)"
SRV="${RUNNER_TEMP:-/tmp}/testworld-tech"
rm -rf "$SRV"; mkdir -p "$SRV"; cd "$SRV"

echo "== NeoForge $NEO server"
curl -fsSL -o installer.jar "https://maven.neoforged.net/releases/net/neoforged/neoforge/$NEO/neoforge-$NEO-installer.jar"
java -jar installer.jar --installServer > installer.log 2>&1 || { tail -50 installer.log; exit 1; }

echo "== Pack files (server side)"
(cd "$ROOT" && packwiz serve --port 8123 > "$SRV/serve.log" 2>&1 &)
SERVE_PID=$!
trap 'kill $SERVE_PID 2>/dev/null || true' EXIT
for i in $(seq 1 30); do curl -fs http://localhost:8123/pack.toml >/dev/null && break; sleep 1; done
curl -fsSL -o packwiz-installer-bootstrap.jar https://github.com/packwiz/packwiz-installer-bootstrap/releases/latest/download/packwiz-installer-bootstrap.jar
for try in 1 2 3 4; do
  java -jar packwiz-installer-bootstrap.jar -g -s server http://localhost:8123/pack.toml && break
  [ "$try" = 4 ] && exit 1; echo "installer failed, retry $try"; sleep $((try*45))
done
rm -rf saves

echo "eula=true" > eula.txt
cat > server.properties <<PROPS
level-name=world
level-type=${LEVEL_TYPE/:/\\:}
generator-settings=
gamemode=creative
difficulty=normal
online-mode=false
spawn-protection=0
server-port=25599
PROPS
mkdir -p world/datapacks
cp -r "$ROOT/saves/$FOLDER/datapacks/test_world" world/datapacks/

echo "== Start server"
echo "-Xmx6G" > user_jvm_args.txt
mkfifo console
exec 3<>console
./run.sh nogui < console > server.log 2>&1 &
PID=$!
for i in $(seq 1 1200); do
  grep -q 'Done (' server.log && break
  kill -0 $PID 2>/dev/null || { tail -100 server.log; echo "server died"; exit 1; }
  sleep 1
done
grep -q 'Done (' server.log || { tail -100 server.log; echo "server did not start in 20 min"; exit 1; }
send() { echo "$*" >&3; sleep 3; }
send "datapack enable \"file/test_world\""
send "function test_world:setup"
sleep 10
send "save-all flush"
sleep 10
send "stop"
wait $PID || true

echo "== Package world"
python3 "$ROOT/scripts/test-worlds/fix_level.py" world/level.dat "$NAME"
rm -rf "$OUT/$FOLDER"; mkdir -p "$OUT/$FOLDER"
for f in level.dat region entities poi data serverconfig DIM-1 DIM1 dimensions; do
  [ -e "world/$f" ] && cp -r "world/$f" "$OUT/$FOLDER/"
done
cp server.log "$OUT/$FOLDER-server.log"
find "$OUT/$FOLDER" -type f -empty -delete
du -sh "$OUT/$FOLDER"; find "$OUT/$FOLDER" -type f | head -50
