#!/bin/bash
# Picture of the title screen, offscreen, with its own config and data folder like shots.sh.
# Usage: title.sh OUTDIR [GUI_SCALE]    100 shows the 1x sprites, 200 the 2x, 400 the 4x. BASESET=file.tar for another set.
set -eu
OUT=$1; SCALE=${2:-100}
TAR=$(realpath "${BASESET:-$(ls -t "$HOME"/slopengfx2/work/dist/*.tar | head -1)}")
mkdir -p "$OUT"; OUT=$(realpath "$OUT")
RUN=$(mktemp -d); trap 'rm -rf "$RUN"' EXIT
cp -r "${OTTD:-$HOME/slopengfx2/openttd}/." "$RUN/"
cp "$TAR" "$RUN/baseset/"
mkdir -p "$RUN/scripts" "$RUN/screenshot"
SET=$(tar xOf "$TAR" --wildcards '*.obg' | tr -d '\r' | sed -n 's/^name *= *//p' | head -1)
printf '[misc]\ngraphicsset = "%s"\nsoundsset = NoSound\nmusicset = NoMusic\nresolution = 1920,1000\nlanguage = english.lng\ngui_scale = %s\n[gui]\nzoom_min = 0\n[network]\nparticipate_survey = no\n' "$SET" "$SCALE" > "$RUN/openttd.cfg"
# This runs at the start, and the picture waits for the first frame. "schedule" is no use here: time stands still in the menu.
echo 'screenshot title' > "$RUN/scripts/autoexec.scr"
cd "$RUN"
HOME="$RUN" XDG_CONFIG_HOME="$RUN" XDG_DATA_HOME="$RUN" SDL_VIDEODRIVER=offscreen ./openttd -X -x -c "$RUN/openttd.cfg" -I "$SET" \
	-s null -m null -v sdl -b 32bpp-anim -r 1920x1000 > "$OUT/title.log" 2>&1 &
PID=$!
for ((t = 0; t < 120; t++)); do
	PIC=$(find "$RUN" -name "title.png" -size +0 | head -1)
	[ -n "$PIC" ] && tail -c 12 "$PIC" | grep -qa IEND && break
	sleep .5
done
kill -9 $PID 2>/dev/null || true
wait $PID 2>/dev/null || true
[ -n "$PIC" ] || { echo "no picture, see $OUT/title.log"; exit 1; }
cp "$PIC" "$OUT/title-$SCALE.png"
