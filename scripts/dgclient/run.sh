#!/usr/bin/env bash
set -uo pipefail
mkdir -p /tmp/out
git checkout -q origin/claude/project-thread-n567bo -- scripts/gametest
(cd custom-mods/alekseysprestige && ./gradlew build -q) || exit 1
packwiz refresh
bash scripts/gametest/install.sh client > /tmp/install.txt 2>&1 || { tail -40 /tmp/install.txt; exit 1; }
cp scripts/dgclient/show.js scripts/gametest/visit_hub.js
python3 - <<'P'
p='scripts/gametest/client.sh'; s=open(p).read()
a=s.index("# visit_hub.js does the rest"); b=s.index("alive \"standing in the hub\"")
s=s[:a]+'''sleep 4; xdotool key F1
seen=0; end=$((SECONDS+1500))
while [ $SECONDS -lt $end ]; do
  kill -0 $PID 2>/dev/null || break
  mapfile -t lines < <(grep -aE "Render thread.*\\\\[CHAT\\\\] dg" "$LOG" | sed 's/.*\\\\[CHAT\\\\] //')
  for ((i=seen;i<${#lines[@]};i++)); do
    set -- ${lines[$i]}
    [ "$1" = dgshot ] && import -window root -quality 88 /tmp/out/$2.jpg
    [ "$1" = dgkey ] && xdotool key $2
    [ "${lines[$i]}" = "dg end" ] && end=0
  done
  seen=${#lines[@]}; sleep 0.4
done
grep -a "CHAT\\\\] dg" "$LOG" > /tmp/out/chat.txt
'''+s[b:]
open(p,'w').write(s)
P
bash scripts/gametest/client.sh "$(ls custom-mods/alekseysprestige/build/libs/*[0-9].jar)" > /tmp/out/client.txt 2>&1
grep -anE "ERROR|FATAL" "$RUNNER_TEMP/game.log" | grep -aiE "alekseysprestige|worldgate|depths|kubejs|irons" | cut -c1-300 | head -60 > /tmp/out/client-errors.txt
true
