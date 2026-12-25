#!/usr/bin/env bash
# Temporary: measures boss and suit numbers on a real server. Prints to the log only.
set -uo pipefail
(cd custom-mods/alekseysprestige && ./gradlew build -q > /tmp/gradle.txt 2>&1) & G=$!
export GAME=/tmp/pack/game; mkdir -p $GAME
bash scripts/gametest/install.sh server > /tmp/install.log 2>&1 & I=$!
wait $G || { grep -A3 error: /tmp/gradle.txt | head -40; exit 1; }
wait $I || { tail -30 /tmp/install.log; exit 1; }
NEO=$(grep '^neoforge' pack.toml | cut -d'"' -f2)
rm -f $GAME/mods/alekseysprestige-*.jar; cp $(ls custom-mods/alekseysprestige/build/libs/*.jar | grep -v sources) $GAME/mods/
cd $GAME; rm -rf saves world
echo "@@BEFORE"; ls config config/brandon3055 config/Mekanism 2>/dev/null
curl -fsSL --retry 5 -o installer.jar "https://maven.neoforged.net/releases/net/neoforged/neoforge/$NEO/neoforge-$NEO-installer.jar"
java -jar installer.jar --installServer > /tmp/neo.log 2>&1
echo eula=true > eula.txt; echo -Xmx8G > user_jvm_args.txt
printf 'level-name=world\nlevel-type=skyblockbuilder\\:skyblock\nonline-mode=false\n' > server.properties
L=/tmp/run.log; rm -f con; mkfifo con; exec 3<>con
./run.sh nogui < con > $L 2>&1 & P=$!
for _ in $(seq 400); do grep -q ' BT DONE' $L && break; kill -0 $P 2>/dev/null || break; sleep 1; done
echo stop >&3; for _ in $(seq 60); do kill -0 $P 2>/dev/null || break; sleep 1; done; kill -9 $P 2>/dev/null
echo "@@RESULT"; grep ' BT ' $L | sed 's/.* BT /BT /'; grep -A15 'BT FAIL' $L | head -40
echo "@@KUBEJS"; grep -iE 'kubejs.*(error|failed|recipes)|suits|mekasuit|data_map' $L | cut -c1-400 | tail -20
echo "@@TAIL"; tail -5 $L | cut -c1-300
echo "@@CONFIGS"; find . -path ./mods -prune -o \( -name 'gear.toml' -o -name '*raconic*.cfg' -o -iname '*mekanism*' -path '*onfig*' \) -print
grep -nE "guardian(Health|Shield|Crystal)|energyShieldChg|serverID" config/brandon3055/DraconicEvolution.cfg; wc -l config/brandon3055/DraconicEvolution.cfg; grep -nE "^.mekasuit|\sdamage = " config/Mekanism/gear.toml
echo "@@END"
