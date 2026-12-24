#!/usr/bin/env bash
# Boots the pack on a throwaway headless server and collects logs and registry dumps in out/.
set -uo pipefail
ROOT=$(pwd); OUT=$ROOT/out; mkdir -p "$OUT/logs" "$OUT/jars"
NEO=$(grep '^neoforge' pack.toml | cut -d'"' -f2)
SRV=$RUNNER_TEMP/srv; mkdir -p "$SRV"; cd "$SRV"
curl -fsSL -o installer.jar "https://maven.neoforged.net/releases/net/neoforged/neoforge/$NEO/neoforge-$NEO-installer.jar"
java -jar installer.jar --installServer > "$OUT/logs/installer.log" 2>&1
(cd "$ROOT" && packwiz serve --port 8123 > /dev/null 2>&1 &)
sleep 8
curl -fsSL -o b.jar https://github.com/packwiz/packwiz-installer-bootstrap/releases/latest/download/packwiz-installer-bootstrap.jar
curl -fsSL --retry 5 -o packwiz-installer.jar https://github.com/packwiz/packwiz-installer/releases/latest/download/packwiz-installer.jar
for t in 1 2 3 4; do java -jar b.jar -bootstrap-no-update -g -s client http://localhost:8123/pack.toml && break; [ $t = 4 ] && { tar cJf /tmp/bootcheck.tar.xz -C "$ROOT" out; exit 1; }; sleep $((t*45)); done
rm -rf saves; ls mods > "$OUT/mods.txt"
# dependency metadata only; no mod content is copied
for j in mods/*.jar; do d="$OUT/jars/$(basename "$j" .jar)"; mkdir -p "$d"
  unzip -qo "$j" 'META-INF/neoforge.mods.toml' 'META-INF/jarjar/metadata.json' -d "$d" 2>/dev/null; done
# client-only mods don't belong on a server
for f in "$ROOT"/mods/*.pw.toml; do grep -q 'side = "client"' "$f" && rm -fv "mods/$(grep '^filename' "$f" | cut -d'"' -f2)"; done
# test build of the mod from this branch
cp "$ROOT/scripts/bootcheck/BootTest.java" "$ROOT/custom-mods/alekseysprestige/src/main/java/dev/aleksey/prestige/"
( cd "$ROOT/custom-mods/alekseysprestige" && ./gradlew build -q > "$OUT/logs/gradle.log" 2>&1; ls build/libs )
mkdir -p old && mv mods/alekseysprestige-*.jar old/
cp "$ROOT"/custom-mods/alekseysprestige/build/libs/alekseysprestige-*[0-9].jar new.jar || { cp "$ROOT/out" /tmp/out -r; cd /tmp; tar cJf bootcheck.tar.xz out; exit 1; }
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
cp "$ROOT/scripts/bootcheck/zz_probe.js" kubejs/server_scripts/
boot old world_old old/*.jar 45
export BOOTTEST=1
boot fresh world_new new.jar 60
rm kubejs/server_scripts/zz_probe.js
boot upgrade world_old new.jar 50
cp -r crash-reports "$OUT/logs/" 2>/dev/null
OUTDIR="$OUT" python3 - <<'P'
import json
try:
    d=json.load(open('kubejs/probe/recipes.json'))
    keep={k:v for k,v in d.items() if 'theurgy:' in k and any(x in k for x in ('iron','netherite','nether_star','calcination_oven','liquefaction_cauldron','wither_skeleton','elytra','dragon_egg'))}
    keep.update({k:v for k,v in d.items() if k.startswith('alekseyspack:gate/theurgy') or ('irons_spellbooks' in k and 'mithril' in v)})
    import os; json.dump(keep,open(os.environ.get('OUTDIR','')+'/recipes.json','w'),indent=1)
except Exception as e: print(e)
P
cp "$ROOT/out" /tmp/out -r; cd /tmp && tar cJf bootcheck.tar.xz out && ls -l bootcheck.tar.xz
# run 3: loads chunks around the test player, counts blocks
