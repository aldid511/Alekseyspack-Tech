#!/usr/bin/env bash
set -uo pipefail
mkdir -p /tmp/out
git show origin/claude/project-thread-l48lxq --stat > /dev/null && git checkout -q origin/claude/project-thread-l48lxq -- mods kubejs/server_scripts/magic.js
git checkout -q origin/claude/project-thread-n567bo -- scripts/gametest
cp scripts/dgtest/server.sh scripts/gametest/server.sh
cp scripts/dgtest/BootTest.java custom-mods/alekseysprestige/src/main/java/dev/aleksey/prestige/depths/
(cd custom-mods/alekseysprestige && ./gradlew build -q) > /tmp/out/gradle.txt 2>&1 || { tail -80 /tmp/out/gradle.txt; exit 1; }
packwiz refresh
bash scripts/gametest/install.sh server > /tmp/install.txt 2>&1 || { tail -40 /tmp/install.txt > /tmp/out/install.txt; exit 1; }
bash scripts/gametest/server.sh "$(ls custom-mods/alekseysprestige/build/libs/*[0-9].jar)" > /tmp/out/result.txt 2>&1
L=$RUNNER_TEMP/game.log
grep -E "BT |BOOTTEST" -A12 "$L" | grep -E "BT|BOOTTEST|^\s+at |Exception|Caused" | cut -c1-900 > /tmp/out/bt.txt
grep -nE "ERROR|FATAL|Caused by" "$L" | cut -c1-400 | head -150 > /tmp/out/errors.txt
tail -60 "$L" | cut -c1-300 > /tmp/out/tail.txt
