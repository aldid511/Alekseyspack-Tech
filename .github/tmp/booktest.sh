source scripts/gametest/common.sh
prepare "$1"
cd "$GAME"
printf '%s\n' onboardAccessibility:false narrator:0 renderDistance:4 simulationDistance:5 maxFps:30 \
  pauseOnLostFocus:false fullscreen:false tutorialStep:none joinedFirstServer:true > options.txt
export DISPLAY=:99
Xvfb :99 -screen 0 1280x720x24 > /dev/null 2>&1 &
sleep 3
python3 "$ROOT/scripts/gametest/launch.py" "$NEO" "$GAME" > "$LOG" 2>&1 &
PID=$!
trap 'grep BOOKTEST "$LOG" | sed "s/.*STDOUT\]: /OUT /"' EXIT
wait_for 'Dev joined the game' 900 "the player is in the debug world"
wait_for 'BOOKTEST END' 600 "the book tests are over"
grep BOOKTEST "$LOG"
check_log
kill $PID 2>/dev/null || true
