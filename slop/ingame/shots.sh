#!/bin/bash
# Screenshots of a real, offscreen OpenTTD at 4x zoom. Runs in WSL, with its own config and data folder.
# Usage: shots.sh OUTDIR [COUNT] [YEAR] [COLOUR]   (BASESET=file.tar for another set than our last build)
# FLEET=1..3 shows one lorry of every kind of that generation, FLEET=4 the buses; CLIMATE=arctic or tropic.
# FLEET=5 trains (the 7 newest), 6 monorail, 7 maglev, 8 ships, 9 aircraft, 10 modern, 11 old, 12 helicopter airports. Years that work: 2010 for trains, 2060 for 6 to 9.
# TOWN=100 builds a city instead that grows that many times (FLEET=13), SNOW=100 puts it in the snow of the arctic climate.
# INDUSTRY=1 builds one industry of every kind instead, from that number on (FLEET=13), ONLY=1 just that one; WARM=0 also shows how they are built.
# FLEET=14 or 15 shows all kinds of signals from two sides, SEMAPHORES=1 as semaphores. SIDE=left gives the British ones, right the German ones.
# FLEET=16 shows locks, docks, an aqueduct, tunnels and depots on two plateaus (year 2060 for all kinds of track), FLEET=17 TOWN=100 road works.
# DISASTERS=3 starts one the next day and takes picture n 3 * n days later, with its vehicle in the middle; DICE=n picks other ones, WHICH=1 a second vehicle.
# TREES=2 plants trees all over the map (FLEET=13 leaves it empty otherwise); CLIMATE=toyland works too.
# FLEET=18 shows tram depots; needs NEWGRF=ogfx2_trams.grf (make newgrf/ogfx2_trams.grf), as the game itself has no trams.
# SEA=1 floods the map (oil rig), DESERT=0..100 sets how much of the tropical map is desert, the rest is rainforest.
# Never touches an installed OpenTTD: -X and -c keep every file inside a temporary folder.
set -eu
OUT=$1; COUNT=${2:-6}; YEAR=${3:-1976}; COLOUR=${4:-0}
TAR=$(realpath "${BASESET:-$(ls -t "$HOME"/slopengfx2/work/dist/*.tar | head -1)}")
HERE=$(cd "$(dirname "$0")" && pwd)
GAME=${OTTD:-$HOME/slopengfx2/openttd}
PY=${PYTHON:-$HOME/slopengfx2/tools/venv/bin/python}
mkdir -p "$OUT"; OUT=$(realpath "$OUT")
RUN=$(mktemp -d); trap 'rm -rf "$RUN"' EXIT
# A copy of the game with nothing but our set in it.
cp -r "$GAME/." "$RUN/"
cp "$TAR" "$RUN/baseset/"
mkdir -p "$RUN/newgrf"; for g in ${NEWGRF:-}; do cp "$g" "$RUN/newgrf/"; done
mkdir -p "$RUN/ai" "$RUN/scripts" "$RUN/screenshot"
for d in "$HERE"/ai/*/ "$HERE"/game/*/; do
	to="$RUN/$(basename "$(dirname "$d")")/$(basename "$d")"; mkdir -p "$to"
	for f in "$d"*.nut; do tr -d '\r' < "$f" > "$to/$(basename "$f")"; done
done
SET=$(tar xOf "$TAR" --wildcards '*.obg' | tr -d '\r' | sed -n 's/^name *= *//p' | head -1)
# Flat land. With snow a high plain with a low rim: the game puts the snow line at the lowest land.
"$PY" -c "from PIL import Image; import sys; snow = bool('${SNOW:-}'); i = Image.new('L', (64, 64), 0 if '${SEA:-}' else 60); i.paste(60, (0, 0, 22, 64)) if '${SEA:-}' else i.paste(120 if snow else 60, (12, 12, 52, 52)); i.save(sys.argv[1])" "$RUN/flat.png"
cat > "$RUN/openttd.cfg" <<C
[misc]
display_opt = FULL_ANIMATION|FULL_DETAIL
graphicsset = "$SET"
soundsset = NoSound
savegame_format = none
musicset = NoMusic
resolution = 2800,1200
language = english.lng
[gui]
autosave_interval = 0
zoom_min = 0
show_track_reservation = false
[network]
participate_survey = no
[difficulty]
max_no_competitors = 1
disasters = $([ -n "${DISASTERS:-}" ] && echo true || echo false)
competitors_interval = 0
number_towns = 0
industry_density = 0
raw_industry_construction = 1
max_loan = 20000000
initial_interest = 2
vehicle_breakdowns = 0
[game_creation]
map_x = 6
map_y = 6
landscape = ${CLIMATE:-temperate}
starting_year = $YEAR
tree_placer = ${TREES:-0}
snow_coverage = ${SNOW:-0}
desert_coverage = ${DESERT:-50}
[economy]
inflation = false
multiple_industry_per_town = true
[vehicle]
never_expire_vehicles = true
road_side = ${SIDE:-right}
[station]
never_expire_airports = true
found_town = 1
[game_scripts]
SlopTown = houses=${TOWN:-0},industries=${INDUSTRY:-0},only=${ONLY:-0}
[newgrf]
$(for g in ${NEWGRF:-}; do echo "$(basename "$g") ="; done)
[ai]
ai_in_multiplayer = true
[ai_players]
SlopYard = colour=$COLOUR,fleet=${FLEET:-0}
SlopYard = colour=$COLOUR,fleet=${FLEET:-0}
C
# Parameters of the set (extra-header.pnml), e.g. PARAMS="0 0 0": numbers from parameter 0 on. OpenTTD only reads them without -I.
CHOICE=(-I "$SET")
if [ -n "${PARAMS:-}" ]; then
	SHORT=$(tar xOf "$TAR" --wildcards '*.obg' | tr -d '\r' | sed -n 's/^shortname *= *//p' | head -c 4 | od -An -tx1 | tr -d ' \n' | tr a-f A-F)
	sed -i '/^graphicsset = /d' "$RUN/openttd.cfg"
	printf '[graphicsset]\nname = %s\nshortname = %s\nextra_version = 0\nextra_params = %s\n' "$SET" "$SHORT" "$PARAMS" >> "$RUN/openttd.cfg"
	CHOICE=()
fi
cd "$RUN"
game() { HOME="$RUN" XDG_CONFIG_HOME="$RUN" XDG_DATA_HOME="$RUN" ./openttd -X -x -c "$RUN/openttd.cfg" "${CHOICE[@]}" -s null -m null "$@"; }

# 1. Play without a screen as fast as possible, saving once a month. The null driver cannot take pictures.
echo 'schedule on-next-calendar-month scripts/m1.scr' > scripts/game_start.scr
WARM=${WARM:-4}
for ((i = 1; i <= WARM + COUNT; i++)); do
	{ ((i > WARM)) && echo "save shot$((i - WARM - 1))"
	  echo "schedule on-next-calendar-month scripts/m$((i + 1)).scr"; } > "scripts/m$i.scr"
done
game -v null:ticks=$(( (WARM + COUNT + 2) * 31 * 74 )) -G ${SEED:-5} -g "$RUN/flat.png" -d script=4 > "$OUT/openttd.log" 2>&1 || true

# 2. Load every save offscreen and take one picture. scrollto would only act on the next frame, too late
#    for the picture; the view opens on the middle of the map, so the AI builds there.
#    "quit" would end the game before the file is written.
for ((i = 0; i < COUNT; i++)); do
	SAVE=$(find "$RUN" -name "shot$i.sav" | head -1)
	[ -n "$SAVE" ] || { echo "no save $i, see $OUT/openttd.log"; exit 1; }
	if [ -n "${DISASTERS:-}" ]; then  # from the first save on: cheat, play a few days, save at the end of the month
		SAVE=$(find "$RUN" -name shot0.sav | head -1)
		"$PY" "$HERE/disasters.py" start "$SAVE" "$RUN/cheat.sav" $(((i + 1) * DISASTERS)) ${DICE:-0} >> "$OUT/openttd.log"
		echo 'schedule on-next-calendar-month scripts/later.scr' > scripts/game_start.scr
		echo "save later$i" > scripts/later.scr
		game -v null:ticks=$((((i + 1) * DISASTERS + 2) * 74)) -g "$RUN/cheat.sav" >> "$OUT/openttd.log" 2>&1 || true
		SAVE=$(find "$RUN" -name "later$i.sav" | head -1)
		[ -n "$SAVE" ] || { echo "no save after the disaster, see $OUT/openttd.log"; exit 1; }
		"$PY" "$HERE/disasters.py" look "$SAVE" ${WHICH:-0} | tee -a "$OUT/openttd.log"
	fi
	[ -z "${SEMAPHORES:-}" ] || "$PY" "$HERE/semaphores.py" "$SAVE"
	echo "screenshot big shot$i" > scripts/game_start.scr
	SDL_VIDEODRIVER=offscreen game -v sdl -b 32bpp-anim -r 2800x1200 -g "$SAVE" >> "$OUT/openttd.log" 2>&1 &
	PID=$!
	for ((t = 0; t < 120; t++)); do
		PIC=$(find "$RUN" -name "shot$i.png" -size +0 | head -1)
		[ -n "$PIC" ] && tail -c 12 "$PIC" | grep -qa IEND && break  # a complete PNG
		sleep .5
	done
	sleep .5
	pkill -9 -P $PID 2>/dev/null || true
	kill -9 $PID 2>/dev/null || true
	wait $PID 2>/dev/null || true
	[ -n "$PIC" ] && cp "$PIC" "$OUT/"
done
ls "$OUT"
