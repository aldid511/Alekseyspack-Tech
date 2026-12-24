set -x
ROOT=$PWD; OUT=$ROOT/.github/boot-out; rm -rf $OUT; mkdir -p $OUT
G=/tmp/game; mkdir -p $G
$(go env GOPATH)/bin/packwiz refresh
$(go env GOPATH)/bin/packwiz serve -p 8080 >/tmp/serve.log 2>&1 &
sleep 5
cd $G
curl -sLo b.jar https://github.com/packwiz/packwiz-installer-bootstrap/releases/latest/download/packwiz-installer-bootstrap.jar
curl -sfLo packwiz-installer.jar https://github.com/packwiz/packwiz-installer/releases/latest/download/packwiz-installer.jar
java -jar b.jar --bootstrap-no-update -g -s client http://localhost:8080/pack.toml > $OUT/install.log 2>&1
[ -d saves/TechTest ] && [ -d mods ] || { echo install failed; tail -40 $OUT/install.log; exit 0; }
ls mods shaderpacks > $OUT/files.txt
pip install -q nbtlib
python -c "
import nbtlib
f=nbtlib.load('saves/TechTest/level.dat')
d=f['Data']; d['confirmedExperimentalSettings']=nbtlib.Byte(1); f.save()
"
printf 'onboardAccessibility:false\nnarrator:0\nrenderDistance:6\nsimulationDistance:5\nmaxFps:30\npauseOnLostFocus:false\nfullscreen:false\ntutorialStep:none\nguiScale:2\nfov:0.5\nskipMultiplayerWarning:true\njoinedFirstServer:true\n' > options.txt
unzip -p shaderpacks/Complementary*.zip shaders/lib/common.glsl > $OUT/common.glsl
unzip -p shaderpacks/Complementary*.zip shaders/shaders.properties > $OUT/shaders.properties
cat > /tmp/launch.py <<'P'
from portablemc.standard import Context
from portablemc.forge import _NeoForgeVersion
from pathlib import Path
v = _NeoForgeVersion("21.1.268", context=Context(Path("/tmp/mc"), Path("/tmp/game")))
v.set_auth_offline("Dev", None)
env = v.install()
env.jvm_args.append("-Xmx6G")
env.game_args += ["--quickPlaySingleplayer", "TechTest", "--width", "1280", "--height", "720"]
env.run()
P
export DISPLAY=:99
Xvfb :99 -screen 0 1280x720x24 >/dev/null 2>&1 &
pulseaudio --start --exit-idle-time=-1 || true
sleep 3
timeout 1800 python /tmp/launch.py > /tmp/client.log 2>&1 &
PID=$!
shot(){ import -window root -resize 960x540 -quality 85 $OUT/$1.jpg; }
# wait until the player is in the world, or the game dies
for i in $(seq 72); do
  sleep 10
  # the test world asks to confirm its experimental settings once
  # any confirm dialog left: focus its first button and press it
  if [ $((i % 6)) = 0 ] && ! grep -q "Starting integrated" /tmp/client.log; then xdotool key Tab; sleep 2; xdotool key Return; fi
  grep -q "Dev joined the game" /tmp/client.log && break
  kill -0 $PID || break
  grep -qE "FATAL|Crash Report|Missing or unsupported" /tmp/client.log && break
  if [ $((i % 12)) = 0 ]; then shot 00-wait-$((i / 6))min; fi
done
if ! grep -q "joined the game" /tmp/client.log; then
  shot 01-failed; tail -c 300000 /tmp/client.log > $OUT/client.log
  grep -nE "FATAL|Exception|requires|Missing|joined|Screen|Saving|Preparing|[Ss]hader" /tmp/client.log | head -150 > $OUT/errors.txt
  cp $G/crash-reports/* $OUT/; kill $PID; exit 0
fi
shot 01-joined
sleep 90; shot 02-settled
say(){ xdotool key t; sleep 3; xdotool type --delay 80 "$1"; sleep 1; xdotool key Return; sleep 3; }
say "/hub"; sleep 90; shot 03-hub
xdotool key F1; sleep 5
look(){ say "/tp @s ~ ~ ~ $1 $2"; sleep 25; shot $3; }
look 180 -90 04-up
look 0 -55 05-south
look 180 -55 06-north
look 90 -55 07-west
look -90 -55 08-east
xdotool key k; sleep 40
look 180 -90 09-noshader-up
look 0 -55 10-noshader-south
look 180 -55 11-noshader-north
kill $PID; sleep 5
cp /tmp/client.log $OUT/client.log
grep -nE "ERROR|FATAL|Exception|Crash|Missing or unsupported|requires|joined the game|shader|Iris" $OUT/client.log | head -300 > $OUT/errors.txt
tail -c 400000 /tmp/client.log > $OUT/client.log
ls $G/crash-reports && cp $G/crash-reports/* $OUT/ || true
