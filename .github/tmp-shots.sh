sudo apt-get install -y -qq xdotool imagemagick > /dev/null
shot() { import -window root /tmp/x.png; convert /tmp/x.png -resize 960x540 -quality 70 /tmp/x.jpg; echo "SHOT $1 $(base64 -w0 /tmp/x.jpg)"; }
click() { xdotool mousemove "$1" "$2"; sleep 0.5; xdotool mousedown 1; sleep 0.3; xdotool mouseup 1; sleep 0.5; }
sleep 10; xdotool key e; sleep 8; click 640 704; xdotool type --delay 300 "on a"; sleep 4; shot on-a
grep by-default "$GAME/config/emi.css" | sed 's/^/EMICSS /'
