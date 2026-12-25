# TEMPORARY: types into EMI and takes screenshots.
sudo apt-get install -y -qq xdotool imagemagick > /dev/null
mkdir -p /tmp/shots
shot() { import -window root "/tmp/shots/$1.png"; }
click() { xdotool mousemove "$1" "$2"; sleep 0.5; xdotool mousedown 1; sleep 0.3; xdotool mouseup 1; sleep 0.5; }
typed() { xdotool type --delay 400 "$1"; }
clear_box() { xdotool key ctrl+a BackSpace; sleep 1; }
sleep 10
xdotool key e; sleep 8; shot 01-inventory
click 640 704; shot 02-clicked-search
typed "o"; shot 03-o-at-once; sleep 3; shot 04-o
typed "n a"; sleep 3; shot 05-on-a
clear_box; typed "birch"; sleep 3; shot 06-birch
typed " planks"; sleep 3; shot 07-birch-planks
xdotool key Return; sleep 1; xdotool mousemove 1262 50; sleep 1; shot 08-hover; xdotool key r; sleep 3; shot 09-recipe; sleep 2; shot 10-recipe-later
xdotool key Escape; sleep 2
click 640 704; clear_box; typed "dirt"; xdotool key Return; sleep 3; shot 11-dirt
xdotool mousemove 1262 50; sleep 1; xdotool key r; sleep 3; shot 12-dirt-recipe
cp "$LOG" /tmp/shots/game.log
