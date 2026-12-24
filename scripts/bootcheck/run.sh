#!/usr/bin/env bash
# Boots the pack on a throwaway headless server and collects logs and registry dumps in out/.
set -uo pipefail
ROOT=$(pwd); OUT=$ROOT/out; mkdir -p "$OUT/logs" "$OUT/jars"
NEO=$(grep '^neoforge' pack.toml | cut -d'"' -f2)
# test build of the mod from this branch
( cd "$ROOT/custom-mods/alekseysprestige" && ./gradlew build -q > "$OUT/logs/gradle.log" 2>&1; ls build/libs/*.jar ) || { cp "$OUT/logs/gradle.log" /tmp/gradle.txt; exit 1; }
SRV=$RUNNER_TEMP/srv; mkdir -p "$SRV"; cd "$SRV"
curl -fsSL -o installer.jar "https://maven.neoforged.net/releases/net/neoforged/neoforge/$NEO/neoforge-$NEO-installer.jar"
java -jar installer.jar --installServer > "$OUT/logs/installer.log" 2>&1
(cd "$ROOT" && packwiz serve --port 8123 > /dev/null 2>&1 &)
sleep 8
curl -fsSL -o b.jar https://github.com/packwiz/packwiz-installer-bootstrap/releases/latest/download/packwiz-installer-bootstrap.jar
curl -fsSL --retry 5 -o packwiz-installer.jar https://github.com/packwiz/packwiz-installer/releases/latest/download/packwiz-installer.jar
for t in 1 2 3 4; do java -jar b.jar -bootstrap-no-update -g -s client http://localhost:8123/pack.toml && break; [ $t = 4 ] && { tar cJf /tmp/bootcheck.tar.xz -C "$ROOT" out; exit 1; }; sleep $((t*45)); done
rm -rf saves
# client-only mods don't belong on a server
for f in "$ROOT"/mods/*.pw.toml; do grep -q 'side = "client"' "$f" && rm -fv "mods/$(grep '^filename' "$f" | cut -d'"' -f2)"; done
mkdir -p old && mv mods/alekseysprestige-*.jar old/
cp "$ROOT"/custom-mods/alekseysprestige/build/libs/alekseysprestige-*[0-9].jar new.jar || { cp "$OUT/logs/gradle.log" /tmp/gradle.txt; exit 1; }
echo eula=true > eula.txt; echo -Xmx8G > user_jvm_args.txt; mkfifo con; exec 3<>con
s() { echo "CHECK> $*" >> "$LOG"; echo "$*" >&3; sleep "${W:-3}"; }
boot() { # name world jar seconds
  LOG="$OUT/logs/$1.log"; rm -f mods/alekseysprestige-*.jar; cp "$3" "mods/alekseysprestige-$1.jar"
  printf "level-name=$2\nlevel-type=skyblockbuilder\\\\:skyblock\nonline-mode=false\nserver-port=25599\n" > server.properties
  ./run.sh nogui < con > "$LOG" 2>&1 & PID=$!
  for i in $(seq 1 300); do grep -q 'Done (' "$LOG" && break; kill -0 $PID 2>/dev/null || break; sleep 1; done
  sleep "$4"; W=10 s "save-all flush"; s "stop"
  for i in $(seq 1 60); do kill -0 $PID 2>/dev/null || break; sleep 2; done; kill -9 $PID 2>/dev/null
}
export BOOTTEST=1
boot fresh world_new new.jar 100
grep -E "BOOTTEST|CHECK>" "$OUT/logs/fresh.log" | grep -v "payload\|position packet" | cut -c1-900 > /tmp/boottest.txt
grep -E "ERROR|Exception|Can't keep up|^\s+at dev\.aleksey" "$OUT/logs/fresh.log" | cut -c1-300 | tail -150 > /tmp/errors.txt
tail -40 "$OUT/logs/fresh.log" | cut -c1-300 > /tmp/tail.txt
# run 2
# run 3
# run 4
