#!/usr/bin/env bash
# Temporary: plays the dungeon rules with mock players on a server, restarts it, and looks at the files.
set -uo pipefail
mkdir -p /tmp/work
(cd custom-mods/alekseysprestige && ./gradlew build -q > /tmp/gradle.txt 2>&1) & G=$!
export GAME=/tmp/game; mkdir -p $GAME
bash scripts/gametest/install.sh server > /tmp/work/install.log 2>&1 & I=$!
NEO=$(grep '^neoforge' pack.toml | cut -d'"' -f2)
wait $G || exit 1
wait $I || { tail -30 /tmp/work/install.log > /tmp/install.txt; exit 1; }
rm -f $GAME/mods/alekseysprestige-*.jar; cp $(ls custom-mods/alekseysprestige/build/libs/*.jar | grep -v sources) $GAME/mods/
cd $GAME; rm -rf saves world
curl -fsSL --retry 5 -o installer.jar "https://maven.neoforged.net/releases/net/neoforged/neoforge/$NEO/neoforge-$NEO-installer.jar"
java -jar installer.jar --installServer > /tmp/work/neo.log 2>&1
echo eula=true > eula.txt; echo -Xmx8G > user_jvm_args.txt
printf 'level-name=world\nlevel-type=skyblockbuilder\\:skyblock\nonline-mode=false\n' > server.properties
files() { (cd world/dimensions/alekseysprestige/depths && find . -name '*.mca' -size +0 | sort) > /tmp/files$1.txt 2>&1; }
for run in 1 2; do
  L=/tmp/work/run$run.log; rm -f con; mkfifo con; exec 3<>con
  DGTEST=$run ./run.sh nogui < con > $L 2>&1 & P=$!
  for _ in $(seq 400); do grep -q ' DG t=.* DONE' $L && break; kill -0 $P 2>/dev/null || break; sleep 1; done
  echo stop >&3; for _ in $(seq 90); do kill -0 $P 2>/dev/null || break; sleep 1; done; kill -9 $P 2>/dev/null
  files $run
  grep ' DG ' $L | sed 's/.*DG /DG /' | cut -c1-400 > /tmp/dg$run.txt
  grep -E 'ERROR|FATAL|at dev\.aleksey' $L | cut -c1-300 | tail -40 > /tmp/errors$run.txt
  tail -15 $L | cut -c1-300 > /tmp/tail$run.txt
done
