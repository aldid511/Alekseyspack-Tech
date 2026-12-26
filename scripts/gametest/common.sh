# Shared by server.sh and client.sh. Both run the pack with the mod jar under test, from the repository root.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
GAME="${GAME:-${RUNNER_TEMP:-/tmp}/game}"
LOG="${RUNNER_TEMP:-/tmp}/game.log"
NEO="$(grep '^neoforge' "$ROOT/pack.toml" | cut -d'"' -f2)"
PID=

# Swaps the pack's released mod for the one under test, and starts with no worlds.
prepare() { # mod jar
  rm -f "$GAME"/mods/alekseysprestige-*.jar
  cp "$1" "$GAME/mods/"
  rm -rf "$GAME/saves" "$GAME/crash-reports"
  mkdir -p "$GAME/saves"
}

# Prints why the test failed in the run itself, then stops it.
fail() {
  local report
  echo "::group::Last 150 lines of the log"; tail -n 150 "$LOG" 2>/dev/null || true; echo "::endgroup::"
  report="$(ls -t "$GAME"/crash-reports/*.txt 2>/dev/null | head -1 || true)"
  if [ -n "$report" ]; then echo "::group::Crash report"; head -n 120 "$report"; echo "::endgroup::"; fi
  echo "::error::$*"
  [ -z "${GITHUB_STEP_SUMMARY:-}" ] || echo "**Failed:** $*" >> "$GITHUB_STEP_SUMMARY"
  [ -z "$PID" ] || kill -9 "$PID" 2>/dev/null || true
  exit 1
}

pass() {
  echo "PASS: $*"
  [ -z "${GITHUB_STEP_SUMMARY:-}" ] || echo "**Passed:** $*" >> "$GITHUB_STEP_SUMMARY"
}

# Waits for a line in the log. Fails early if the game stops or writes a crash report.
wait_for() { # pattern, seconds, what it means
  local end=$((SECONDS + $2))
  until grep -qE "$1" "$LOG"; do
    alive "waiting for: $3"
    [ $SECONDS -lt $end ] || fail "Timed out after $2 seconds, waiting for: $3"
    sleep 2
  done
  echo "OK: $3"
}

alive() { # what was going on
  if compgen -G "$GAME/crash-reports/*.txt" > /dev/null; then fail "The game crashed while $1"; fi
  kill -0 "$PID" 2>/dev/null || fail "The game stopped while $1"
}

# Problems the game survives. Other mods log harmless errors, so only the pack's own code counts.
check_log() {
  local bad
  bad="$(grep -E '^\s+at .*dev\.aleksey\.prestige\.|/(ERROR|FATAL)\] \[(dev\.aleksey|de\.al\.pr\.|alekseysprestige)' "$LOG" | head -20 || true)"
  [ -z "$bad" ] || { echo "$bad"; fail "Aleksey's Prestige logged an error"; }
  bad="$(grep -E 'KubeJS .*with [1-9][0-9]* errors|with [1-9][0-9]* failed recipes' "$LOG" || true)"
  [ -z "$bad" ] || { echo "$bad"; fail "A KubeJS script or recipe failed to load"; }
  # An error thrown while a script runs (inside an event) is not in that count. KubeJS logs it as an ERROR
  # in the main log and in logs/kubejs/, and skips the rest of that event, so its recipes are not changed.
  bad="$({ grep -hE '/(ERROR|FATAL)\] \[KubeJS (Startup|Server|Client)' "$LOG"
           grep -hE '\[(ERROR|FATAL)\]' "$GAME"/logs/kubejs/{startup,server,client}.log; } 2>/dev/null | head -20 || true)"
  [ -z "$bad" ] || { echo "$bad"; fail "A KubeJS script logged an error"; }
}
