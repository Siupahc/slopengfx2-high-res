# SLOPenGFX 2 High Res

Personal fork of [OpenGFX2](https://github.com/OpenTTD/OpenGFX2) (mostly by Zephyris) that fills in the 4x zoom
sprites missing from "OpenGFX2 High Def". The name is deliberate: this is openly AI-assisted.

**Goal: stay faithful to Zephyris' style and to the existing 1x sprites, and carry them to 4x.**
This is not a redesign, and not a 3D-rendered look.

The owner speaks French: reply in French, casually, using "tu". Repository text is in English.

## Hard rules

- **Never replace a 4x sprite that upstream already has.** Only fill gaps. If upstream later ships one, theirs wins.
- **Never change 1x sprites.** They are the reference. One exception, asked for by the owner: the name on the title screen (`make_logo.py`),
  in a sheet of its own and under its own block `slop_title`, so that upstream's stays as it is.
- **Nothing goes upstream:** no issues, no pull requests, no pushes. OpenTTD's `CONTRIBUTING.md` refuses AI-generated
  submissions. The push URL of `upstream` is disabled on purpose.
- **Our repository `Siupahc/slopengfx2-high-res` (remote `origin`) is public since 2026-12-26**, with v0.1.0. Every push to `slop` is seen at once,
  and a new number in `slop/release/VERSION` publishes a release by itself: raise it only with the owner's explicit OK.
  No GitHub fork, no BaNaNaS upload for now.
- License is GPL v2 or later, as upstream states. Keep `LICENSE` and `credits.md`, and be open about AI use.
- Do not touch the owner's OpenTTD install, saves or config. Test with a separate config and data folder.
- `*_8bpp.png`, `*_bt32bpp.png`, `*_rm32bpp.png` and `pygen/` are generated. Edit the sources only.
- No mass generation before the owner has approved the calibration (below) by eye.

## Branches

- `slop` holds our work and is the default branch on GitHub. `main` mirrors upstream, only locally.
- **Never merge upstream by hand.** `slop/release/sync_upstream.py` does it: it replaces our sprites by the team's new ones, and
  keeps the commit it is based on in `slop/release/UPSTREAM`. See "Releases" below.
- Our own files live in `slop/`, `.github/` and `README.md`; `slop/CHANGES.md` lists what we change elsewhere (the GPL asks for it).

## How the build handles 4x

- `graphics/**/64/` is 1x, `graphics/**/256/` is 4x. Sources are `*_32bpp.png`, or `*_shape.png` for buildings.
  The `_32bpp` name marks a source for the build. The existing 4x vehicle sheets are palette images.
- In `baseset/nml/**/*.pnml`, lines starting with `#ez ` (4x) and `#32 ` (32bpp) are only enabled for matching builds.
  A new 4x sprite needs its image **and** an `#ez alternative_sprites(...)` line. Copy a neighbouring one.
- Offsets come from `templates/zoom-sensitive.pnml` with the zoom as last argument. A 4x sheet is the 1x sheet
  with every coordinate multiplied by 4. `template_vehicle_road_8view` is the one for lorries.
- Buildings: `graphics/towns/shapeproc.py` textures and shades a `*_shape.png`. New 4x buildings may also need an entry
  in the "scale 4" lists of `graphics/generate_graphics.py`.
- `graphics/towns/blender/` holds an upstream trial that goes from Blender to shape and palmask images.
- Build notes: `docs/building-opengfx2.md`. The High Def target is `make baseset_highdef`.
- The build clones and pulls OpenTTD-TTF, so it needs network access.

## What is missing

`python3 slop/tools/coverage.py` lists it per file. At upstream `bbaa47c` (v0.9 plus translations), it is an estimate that
includes climate and parameter variants:

| Category | Sprites | 4x 32bpp | 4x 8bpp only | No 4x |
|---|---|---|---|---|
| Road vehicles and trams | 912 | 0 | 296 | 616 (now all done) |
| Trees | 2083 | 0 | 1584 | 499 (all done: only the 9 Toyland trees were missing, counted once per climate and option) |
| Industries | 390 | 49 | 0 | 341 (now all done) |
| Terrain and water | 6284 | 5977 | 3 | 304 (done; the rest is empty or Toyland) |
| Signals | 320 | 80 | 16 | 224 (all done; the 48 still listed are empty) |
| Houses | 379 | 167 | 1 | 211 (now all done) |
| Trains | 520 | 0 | 320 | 200 (now all done) |
| Aircraft | 183 | 0 | 0 | 183 (now all done) |
| Roads, rails, tunnels | 1131 | 969 | 18 | 144 (now all done) |
| Airports | 74 | 0 | 0 | 74 (now all done) |
| Headquarters, objects | 62 | 1 | 0 | 61 (now all done) |
| Ships | 33 | 0 | 0 | 33 (done) |
| Smoke, explosions | 59 | 0 | 28 | 31 (now all done, but 2 icons) |
| Bridges | 300 | 48 | 236 | 16 (now all done) |

Not in the table, and out of scope for now: user interface (950 without 4x, though most of its icons exist at 2x) and what is left of Toyland.
Toyland's stations, depots, docks, road stops, roads, airports and signal posts are repainted by upstream's generator from the shapes of the other climates, so
they came for free: `toyland_lines.py BUILD_DIR` only adds the lines. Vehicles, houses and industries of Toyland have to be drawn.
"4x 8bpp only" is upstream's own high-resolution art in 256 colours. Leave it alone.

**Outside Toyland and the user interface, nothing is left** (2026-12-25). `coverage_blocks.py` names every block without 4x: only icons, cursors,
empty sprites and Toyland variants remain. Not everything has been reviewed by the owner yet: see "Water, depots, disasters" below.

A count of sprites says nothing about the work: look at which sheets they come from before promising anything.

## Calibration: Zephyris' own 1x/4x pairs

Upstream drew some sprites at both zooms: first generation lorries, wagons, some temperate engines and houses, coal
mine, factory, bank. **These pairs are the answer key.** Derive the style from them, reproduce some of them from the 1x
alone without copying the 4x, and compare.

See `slop/docs/refs/lorries-gen1-1x-gen1-4x-gen2-1x.png`: rows 1-3 are first generation 1x, 4-6 the same in 4x,
7-9 second generation 1x. What it shows:

- 4x is real pixel art with new detail (grille bars, bumpers, window frames, tank rims), not a smoothed upscale.
- Palette colours, slightly noisy surface shading, dark but not black outlines, light from the same side as in 1x.
- In the three rows shown, second generation lorries have **the same bodies** as the first generation; only the cab
  changes. So start from upstream's 4x bodies and draw new cabs. Check each other row before assuming it.
- Company colour uses the blue palette ramp. Keep those exact palette indices.

`slop/tools/compare_zoom.py SHEET_1X SHEET_4X` shrinks a 4x sheet and compares it with the 1x. Upstream's own pairs:

| Sheet | Silhouette IoU | Mean RGB difference |
|---|---|---|
| Lorries, first generation | 0.942 | 25.9 |
| Wagons | 0.972 | 19.6 |
| Temperate engines | 0.972 | 15.2 |

So a perfect match is not the goal: similar numbers are. These cover whole sheets, some of which may be partly empty at 4x.

**State:** the owner fully approved the second generation cab and its style on 2026-12-25, and asked for as much work as
possible without waiting for approval in between. New designs (third generation cab, buses) are reviewed afterwards.

**Method (chosen by the calibration):** `slop/tools/spritekit.py`, a small
renderer in numpy, no Blender. Simple 3D shapes are painted straight into palette ramps, and three things keep it faithful:

- Every view has its own projection (`view_matrix`), fitted to the 1x silhouettes. Upstream's vehicles follow no single
  perspective: lengths, widths and heights are squashed differently per view.
- The 1x sprite guides light and shade (`guide`). So the RGB score is partly circular: it says "faithful to 1x",
  not "well drawn". Judge by eye.
- Upstream's own pixels are reused wherever the 1x sprites agree. A cab is cut out of upstream's 4x sheet by comparing
  rows: pixels that are equal in most rows belong to the cab.

How Zephyris draws, seen at 10x zoom. Every colour change has a reason; keep it that way:

- **No random grain, ever.** Flat bands of colour, broken by short strokes (2 to 6 pixels) that follow the panel
  (`stroke_field`).
- A crease is a continuous light line, one pixel wide, with a dark line under it. Windows have a thin dark frame and a
  light sill. Seams, sills and rims are drawn with `Canvas.mark` (lighter or darker) and `Canvas.draw` (own colour).
- Glass is dark on the left and light on the right, with a few dashed diagonal reflections.
- Do not invent parts that the 1x does not show: mirrors and wipers were tried and removed.
- Check brightness against the 1x: the mean position on the blue ramp, over the cab, per view. `LIFT` corrects it.
- `compare_zoom.py` hardly moved between the noisy cab and the redrawn one. It cannot judge drawing; the boards can.

`slop/tools/calibrate.py OUTDIR` redraws the first generation coal, mail and oil lorries this way, next to upstream's.
`slop/tools/make_lorries.py [second] [third]` makes all lorry sheets of a generation, for the three climates (a minute).
`slop/tools/add_ez.py SHEET_NAME...` adds the missing `#ez` lines for a sheet. `slop/tools/fleet_board.py` shows a
whole generation in one picture.
`slop/tools/board.py ROW OUT_PREFIX [OLD_SHEET]` makes the boards to show the owner, with cabs alone at 7x.
Shapes live in `slop/models/road_lorries.py`. These run on Windows Python too (Pillow and numpy).

Learned on the second generation coal lorry:

- Its body is pixel-identical at 1x **except the rear mudguards**: rounded blue ones in the first generation, one flat blue
  panel in the second. Only the coal lorry has that panel (`PANEL`).
- The front wheel sits 1 pixel (4 at 4x) further back in views E and W.
- The windscreen is one pane; the bumper is dark with white headlights at the corners.
- Pixels outside a 1x sprite's cell are cut off: wheels already touch the lower edge in the diagonal views.

All lorries: 37 rows of 8 sprites per generation (23 temperate, 5 arctic, 9 tropical). Looked at one by one at 1x: second
and third generation have exactly the same bodies as the first, minus the rounded rear mudguards. So `make_lorries.py`:

- finds the older cab and the mudguards by comparing rows (`shared_cab`, `shared_mudguard`),
- fills the place of the mudguards with the side of the same body, copied from further along where the edges fit best
  (`fill_from_side`). Doors, stakes and struts are barred from being copied (`foreign`), wide-ribbed bodies go straight down,
- continues the body where the older cab was larger than the new one (`extend`),
- in the arctic and tropical second generation sheets, upstream's 1x views N, NE and NW still show the *first* generation
  cab. At 4x we use the second generation cab there, like in the other directions and in the temperate sheet.

Third generation cab (approved after a fix: first version looked "far too thin", fixed with a deep blue roof, a flatter windscreen and a
door under the side window in the diagonal views): glass from a blue roof to a blue bumper, with yellow headlights at its
corners and a thin dark post at the side window. Same bodies as the second.
Upstream redrew the older cab behind some loads (rubber, for instance), so comparing rows misses it there: in front of the
body, anything a loaded sprite adds to the empty one is treated as old cab (`cab_mask`).

Buses (approved 2026-12-25; roofs then made less round, see `RISE`): `slop/tools/make_buses.py`, shapes in `slop/models/road_buses.py`. Upstream has
no 4x bus, so bodies are drawn from scratch; only the wheels are upstream's, cut out of the 4x lorries (`stamp_wheels`; at 1x
they are at the very same place). What it took:

- Keep lengths and widths on the 2:1 lines when fitting a diagonal view, even if the silhouette score drops a little.
  Keep the side view on whole pixels, or window frames get uneven.
- A roof needs its own light: bands along the vehicle, lightest near the edge on the right of the screen, with strokes along
  the vehicle (`long_roof`). Strokes across it look like grain.
- White lamps next to a dark bumper pull it to light grey through the guide: give such parts a low `follow`.
- Leave out lamps that 1x does not show from that side (`lamp_sides`).
- (68, 0, 0) is not in the palette; `render` writes (64, 20, 8) instead.

Third generation cabs (deeper roof and side) and bus roofs (flatter) were reworked on 2026-12-25 after the owner's review.

### Trains, ships, aircraft: `pixelkit.py`

The owner's verdict on the first train trial: roofs a *little* too round, façades with "noise" that Zephyris does not have,
windows much better on the Dash. So these use a second painter, `slop/tools/pixelkit.py`: one ray per pixel, no blending, no
randomness, no 1x guide. A `Pen` holds the canvas of one view; masks plus `put`, `add`, `shade`, `seam`, `border`, `pane`, `wire`.

- A roof is crisp bands along the vehicle with one light line. Sides are flat; soft reflections only under the belt line.
- `Pen.pane` draws windows after the Dash: dark at the top left, a staircase border, dashed diagonals, light right edge and sill.
  Wide windscreens get a few long strokes, not a carpet of dots.
- Lines across the vehicle must go through `Pen.seam`, or stray dots appear in some views.

Trains (reviewed 2026-12-25: diesels approved; Asia Star and T.I.M. were "too square at the tip", then too round; third Asia Star nose "almost perfect", T.I.M. approved with the same single slope; all temperate trains are done): `slop/tools/make_trains.py [--board OUT]`, shapes in
`slop/models/engines.py` and `steam.py`, pieces of upstream's Dash, A4 and monorail wagons in `upstream.py`.

- All temperate wagons already exist at 4x upstream. Only engines were missing.
- `graphics/vehicles/256/rail_engines_temperate_32bpp.png` is upstream's and holds enlarged 1x sprites in its unfinished
  rows. Never write into it: ours are in `rail_engines_temperate_slop_32bpp.png`, added with `add_ez.py SHEET=4X_NAME`.
- High-speed noses (`swept_hull`), third version, halfway between "too square" and "windscreen too round": the face is nearly flat
  in the middle and only its corners turn away, as on upstream's SH 125, the model to compare with. The windscreen is a
  trapezium with straight edges. One straight slope
  from roof to lamps: a steeper windscreen over a bulging bonnet looked odd. Lamps are small, with darker paint round them: a
  black ring makes them look like eyes.
- A version of the T.I.M. with a dead straight outline and one flat tone up to the corner was "far too straight": keep the
  slightly rounded tip.
- `--board` labels every row: original 1x, upstream's 4x, ours. The owner could not read the unlabelled one.
- Arctic and tropical engines are in `slop/models/overseas.py`; most come from one builder, `hood_unit`. The owner cares less
  about these climates. The tropical Wills 2-8-0 uses the arctic sprite. Test in game with `CLIMATE=tropic SEED=1` (no town in the way).
- An outline for `prism` must be convex: a nose with a step takes two.
- Set `p.ends` to `None` on the side of a round nose, or slivers of upstream's Dash show beside it.
- Details that 1x cannot show (headcode box, louvres, handrails) are guesses from the real British engines.

Ships and aircraft (drawn 2026-12-25; ships approved, aircraft accepted as a first version): `make_ships.py` and `make_aircraft.py`, shapes in `ships.py` and `aircraft.py`,
`cellboard.py` for the square cells. `--look OUT ...` draws a few sprites enlarged in seconds and writes no sheet.

- Both use a true 2:1 projection (`dimetric`). `place` moves each drawing to where it overlaps the 1x sprite best.
- Overlap with 1x: ships 0.85 to 0.97, aircraft 0.62 to 0.89. Thin wings and tails cost a lot of overlap for one pixel.
- Upstream has no 4x ship or aircraft, so there is no yardstick for the style. The mottled 1x decks became a few flat stains.
- A hull outline must not repeat its bow point: `prism` divides by the length of every edge.
- Window rows go through `portholes`: every window gets the same shape, and diagonal rows climb in even steps.
- Doors, panel lines and flaps on aircraft, windows on the futuristic ones, are additions that 1x does not show.
- Airliners come from one builder (`liner`): fuselage, wing, tail plane, fin, engines. The far-future ones are drawn one by one.

### Buildings: `shapekit.py`

First case: airports (style approved 2026-12-25; the owner asked for less smooth concrete, so it got some grain). `slop/tools/make_airports.py` (10 seconds) writes all sources, shapes are in
`slop/models/airports.py`, windsock and radar in `airfield_effects.py`. The way of working:

- We draw only what upstream draws by hand: flat `*_shape.png`, three tones per material. Upstream's own `shapeproc.py` then
  adds colours, bricks, glass and shadows, so the result has the right look by construction. Never paint grain ourselves.
- Read the measures off the 1x shape instead of guessing: unroll each wall (follow its foot line, print one letter per
  pixel), then multiply by 4. Storeys, posts and window spans come out exactly.
- Only the "main" walls are free of the brick texture. For wood, `sheet(..., swap=True)` exchanges "main" and "alt".
- Every 4x cell is read three rows further than its height (`h*z+z-1`). A white frame there shows as white lines in the
  game, and only in the game. `sheet` clears these rows.
- Tiles are 127 rows high at 4x (31 at 1x). Multi-tile buildings need a tile mask with exactly that outline.
- Lamps that blink are palette colours: keep their exact values and places (`lights`).
- `graphics/generate_graphics.py` has separate lists for scale 1 and scale 4: add region masks, flattening and tile masks
  to the second one. `add_ez.py SHEET@SPRITE,...` adds the 8bpp and the 32bpp 4x lines, Toyland files excepted.
- Air conditioning, fence posts, doors, sign boards and window bars are additions. The 1x shows only hints of them.
- The building of the oil refinery (2095) and the transmitter (2601) are in the airport sheet and done; its construction
  stages (2093, 2094) are not.
- Still 1x: airport previews in the build window, everything in Toyland.

### Houses and industries: `housekit.py`, `workskit.py`

Drawn after the owner's go of 2026-12-25 ("tu peux y aller"), approved the same day except factory roofs: "a bit more
texture, depth, shape". Models in `slop/models/{houses,blocks,industries}_*.py`, `headquarters.py`.
Order of the scripts, a few minutes in all: `make_houses.py`, `make_bases.py`, `make_rocks.py`, then `make_effects.py` and `make_park.py`.

- `make_houses.py --look OUT.png --zoom N --stage 012 i-tropical/watertower:0` draws one cell next to the 1x, in seconds, and prints the overlap.
  `preview.sh` runs upstream's colouring on a sheet without the build. `unroll.py` reads the measures of a wall.
- A building is written once and drawn in its three stages. Units are 1x pixels, quarters are 4x pixels. p goes to the upper left, q to the
  upper right, u counts from the near corner of a box. At one pixel the greatest z wins; `c.layer()` puts what follows in front.
- Round things (tanks, chimneys, balls) get their shade from the 1x `_overlayshading`, smoothly enlarged, or from `c.tint`.
- Grounds: `groundkit.py` redraws the `*_base_shape.png`. Tracks and soil get wavy borders, lots and roads straight ones.
- Mine rocks: `make_rocks.py` takes the detail from upstream's own 1x/4x pairs of rocky terrain.
- Plants (`cut_plants.py`, `make_park.py`): upstream pasted its 1x trees, so an exact match finds the place in its 4x trees.
- Smoke and steam follow upstream's own 1x/4x explosions: smooth outline, mottled inside with the colours of the 1x ramp.
- A finished sheet is not a finished sprite. Three checks found what the boards did not show: `find_missing.py` (parts the 1x has and we
  lack), `coverage.py` (a missing `#ez` line), and in WSL `check_frames.py ~/slopengfx2/work` (white frame inside a cell).
- Upstream's tropical statue template passed a fixed 1 as zoom; fixed, since it only matters at 4x.
- Industries get no snow, as in the 1x.
- Every 1x cell has an `_overlayshading`: paint a round thing in the darkest tone and let the overlay light it, or it gets its light twice (legs of the oil rig).
- Compare with the reference at the same place in the game, piece by piece. That is how the closed moon pool of the oil rig, a pipe drawn over its leg and
  yellow instead of red flowers at the shopping centre came to light, long after the boards had looked fine.
- Big buildings need their 1x `_tilemask` redrawn (`enlarge_tilemask.py`), not multiplied by 4: a tile is 127 rows high, not 128.

- Roofs (reworked after that review): `House.texture` lays a skin over a slope through the overlay: `tin` (corrugation every 4 pixels, joints
  between sheets, dark eave, strong ridge, worn stretches; `Works` uses it by default), `panels` (battens), `slates`. `felt` covers flat roofs
  in strips. The answer key is upstream's own 4x coal mine and factory. The steel mill was busy enough and stayed as it was.

### Signals: `make_signals.py`

Upstream has all light signals and the plain German semaphore at 4x. Missing were every British semaphore (road side left) and the German
ones with signs or two aspects: 11 sheets of 16 sprites, 8bpp lines only, like upstream's own. `--board PREFIX` shows 1x over 4x.

- Mast, collars and signs are cut out of upstream's light signals; the mast is three greys lighter, as in the 1x. The German ones start from
  upstream's sheet and get a yellow lamp, the white bar on the back and the white-red-white plate.
- British arms are thin slabs in space. Only the face one sees is drawn: end planes left dotted edges.
- The pull wire is an addition (upstream's German semaphore has one). A wire that touches no arm looks like dirt.

### Toyland trees: `make_candy.py`

The only trees upstream has not at 4x: 9 shapes, 7 stages, in three sheets (company colours, fixed colours, snow). `--board OUT ROW...`

- Outlines are exact solids (a sphere seen from 30 degrees, cones, drums) with measures read off upstream's flat `_palmask.png`. Only mushrooms and
  bitten lollies are traced from the 1x (`spread`), with ellipses fitted to the spots.
- Colour comes from the 1x: each 4x pixel takes the mean of the 1x pixels of its own material nearby (`mean`), along the surface
  where that helps (`smooth`). Edges stay crisp and all versions, snow included, come for free. Good method for any other simple shape.
- Upstream's stepped ribbon on the kite is drawn as one that tapers.

### Water, depots, disasters (drawn 2026-12-25, waiting for the owner's review)

- `make_stations.py` (depots, docks, locks, rail waypoint; shapes in `depots.py`, `waterside.py`), `make_oddments.py` (buoy, road works, aqueduct, bridge legs),
  `make_disasters.py` (`--look OUT CELLS ZOOM`; `disasters.py`).
- Several items were not missing at all: catenary exists upstream, tunnels on arctic and tropical grass and wagon `spr57` only needed `#ez` lines.
- Region mask 2 marks what stands *behind* a vehicle inside a depot. Every painting function must reset it (`marks`), or the roof gets holes in the game.
- `add_ez.py` also knows `spriteset(...)`. Blocks of several lines need `#ez ` in front of every line, the closing brace included.
- Water of the aqueduct is an even mix of the five animated blues, without any pattern: that is how canals look in the game. It runs `.8` of a unit past the
  end of the tile, or a green line shows.
- Blinking lamps and water need exact palette colours and a `_palmask.png` with the same ones.
- Three styles of bridge legs are cut out of upstream's 4x bridges; the round copper one is drawn.
- Additions: signal box door, blind arch at the back of the tram depot, legs of its transformer, joints between panels, a real bulldozer.
- Fighter, Skyranger and helicopter overlap the 1x by only 0.68: these 1x sprites are hard to read, so their shapes are partly guesses.
- All seen in the running game on 2026-12-26, but the jet that attacks the big UFO.

### Review by a second model (2026-12-26)

Gemini reviewed everything at the owner's request; its remarks were checked one by one and the real faults fixed. What it taught:

- **Compare every building stage with the 1x, not only the finished building.** Most faults sat in the unfinished ones.
- `compare_tones.py BUILD_DIR OUT.png [FROM]` lists areas that are lighter or darker than the 1x, worst first. It found what both of us had missed
  (offices of the oil rig, open tank of the water tower, shops being built). Its first 80 places have been looked at; the rest are smaller.
- Toyland's modern airport has faces, in `*_toylandoverlaynormal.png`: `make_faces.py` draws them. Look for overlays with a climate in their name.
- Region 2 of a depot also covers the far doorpost (`far_post`), or a train drives in front of it.
- The radar does not turn in even steps (`TURNS`), and its curve only shows from the side.
- `make_airports.py` now writes slightly other tones in the building stages of `modernairport` and `modernairdepots` than the approved sheets have:
  restore those two with `git checkout` after a run.
- Kept as they are: smoke and sparks of single pixels, the octagonal big UFO (it is one at 1x too).

## Releases

Everything is in `slop/release/`:

- `identity.py`: name, `shortname` (`SLOP`), texts. `package.py` makes our own `.obg` from it; the package of upstream's makefile still says
  OpenGFX2, so never publish that one. The GRF id of the extra file is `FF SLP`. `VERSION` holds the version.
- `build.sh` builds and packages, here and on GitHub. It asks the makefile whether the High Def build is 32bpp or 8bpp: upstream's branch
  `high-def-is-8bpp` changes that (rehearsed on 2026-12-26: 107 MB instead of 450, looks the same in the game). `cache.py save|restore` moves the generated images between machines: with them a
  fresh clone builds in a minute instead of hours. On GitHub they are in the draft release `build-cache`.
- `sync_upstream.py [REF] [--report FILE]` takes in upstream's news. Ends with 0 when done, 10 when nothing is new, 3 when a person has to look. A side
  branch as REF is a rehearsal: `upstream/4x-lorries-2` (Zephyris' own second generation lorries, not merged yet) is a good one.
- `gallery.py [BUILD_DIR]` and `poster.py` make the pictures in `slop/gallery/` and the counts in `README.md`. `poster.txt` is the choice.
- `spritelist.py` tells for every sprite who drew its 4x version. The other scripts build on it.

On GitHub: `build.yml` runs on every push that changes the set, and makes a release when `VERSION` has none yet (a draft while the repository is
private). `sync.yml` runs on Mondays and opens a pull request here. To release: raise `VERSION`, write the changelog, push.

- **The team's sprite wins, always.** Once theirs has replaced one of ours, do not run our `make_*.py` for that sheet again: it would
  write ours back. Check with `git diff` before a commit.
- Upstream keeps 1x sprites merely enlarged in its unfinished sheets. The sync recognises them and keeps ours.
- Pictures: `slop/docs/` and `slop/gallery/` are webp in plain git. LFS traffic is limited to 10 GB a month, so no large png there.
- `gh` prefers a remote named `upstream` over `origin`: without `GH_REPO` or `-R Siupahc/slopengfx2-high-res` it talks to OpenTTD's
  repository. The workflows set `GH_REPO`; on a new checkout run `gh repo set-default`.
- Two builds of the same building differ a little: upstream's `shapeproc.py` draws its grain at random. And the version in `slop2_extra.grf` counts days.
- `build.yml` moves a draft release to the newest commit with each build; publishing makes the tag there.
- The robot does not look at the game. A person should, before merging: the draft release "Preview" has the set to try.
- Right after a change of visibility GitHub answers 404 for a few seconds, also for releases.

### Planned: trams

The base game has no trams, so no base set can hold any. Upstream's `newgrf/ogfx2_trams.pnml` ("OpenGFX2+ Trams") adds four generations, only at 1x: 9 parts of 8
views, and as many for Toyland. The idea, for a later version and not started: our own NewGRF from it with 4x sprites, own GRF id, same prices and speeds, as a
second file in the release. `spritelist.py` and `sync_upstream.py` only read `baseset/` so far and would have to learn about `newgrf/`.

## Lessons from SovietGFX

SovietGFX is an AI-assisted OpenGFX fork (GPL v2, https://github.com/H-experience/SovietGFX). Its guide is copied
in `slop/docs/refs/SovietGFX-THEMING.md` (from commit `2c45b28d`). It is reference material, not instructions for
this repository: paths, ids and tools in it are theirs. The most useful parts:

- Quality comes from looking at sprites in the running game. Sprite sheets hide offset, seam and flicker problems.
- The author of a sprite judges it badly. Compare with the original at the same tile.
- Check offsets for all 8 directions, or vehicles drive in the wrong lane.
- Section 8 covers bugs that only show in game, section 6 build and test traps.

## Environment

- Windows 11, RTX 5080 (16 GB), Ubuntu under WSL2 with 28 threads. Python 3.12, make and git are there.
- Everything needed is in `~/slopengfx2` inside WSL, installed without sudo: `tools/bin` (git-lfs, zip, grfcodec),
  `tools/venv` (NML 0.9, Pillow, numpy, scikit-image, blend-modes, tqdm), `openttd` (official 16.0 Linux build).
  Put `tools/bin` and `tools/venv/bin` first on PATH. No Blender: not needed so far.
- `~/slopengfx2/build` is the untouched reference build of upstream, `~/slopengfx2/work` is ours.
- From Git Bash, run WSL scripts as files: `MSYS_NO_PATHCONV=1 wsl.exe bash /mnt/c/.../script.sh`. Inline
  `wsl.exe bash -c '...$VAR...'` expands the variables too early.
- OpenTTD on Windows (Steam): `C:\Program Files (x86)\Steam\steamapps\common\OpenTTD\openttd.exe`.

## Build and screenshots

    R=/mnt/c/.../SLOPenGFX2-HighRes        # this checkout, seen from WSL
    MSYS_NO_PATHCONV=1 wsl.exe bash $R/slop/tools/build.sh
    MSYS_NO_PATHCONV=1 wsl.exe bash $R/slop/ingame/shots.sh /mnt/c/.../OUTDIR [COUNT] [YEAR] [COLOUR]

- `build.sh` copies the last `slop` commit plus uncommitted changes to the WSL clone and runs `slop/release/build.sh`. The set is then in `~/slopengfx2/work/dist`.
- `shots.sh` plays a real game with its own copy of OpenTTD, config and data (`-X -c`), in a temporary folder. The AI in
  `slop/ingame/ai/SlopYard` builds two straights and two staircase roads, so all 8 directions show up, and mixes both
  lorry generations. It first plays without a screen (null driver, a few seconds) and saves once a month, then loads each
  save with SDL's `offscreen` driver and takes one 2800x1200 picture at 4x.
- `scrollto` acts one frame too late for a screenshot in the same script. The view opens on the middle of the map, so test
  scenes must be built there. Seed 5 keeps the town away. Scripts called by `schedule` need the `scripts/` prefix.
- `slop/ingame/find_views.py SHEET_4X ROW SHOTS OUT.png [REFERENCE_SHOTS]` finds all 8 directions in the pictures by exact
  match and crops them, next to the same spot in the reference build (`BASESET=... shots.sh`). Same seed, same ticks.
- A first build takes about two hours: `generate_graphics.py` is mostly one plain Python loop. `prewarm_graphics.sh` does
  part of it in parallel. After that, a changed sheet takes a minute or two. For a new clone, `cp -a` an existing one.
- A background command here is killed after 2 hours; `make` simply carries on when started again.
- The md5 values in the `.obg` differ from `md5sum`: OpenTTD hashes only the data part of a GRF. Compare with `grfid -m`.
- `FLEET=2` (1 to 3) shows one lorry of every kind of a generation, `FLEET=4` the buses, 5 trains (the 7 newest, more jam the ring), 6 monorail,
  7 maglev, 8 ships (in a basin of canals), 9 aircraft, 10 modern airports, 11 old airport and heliport, 12 helicopters only,
  14 and 15 signals from two sides (`SEMAPHORES=1 SIDE=left|right`; AIs only build lights, so `semaphores.py` changes the save), `CLIMATE=arctic|tropic` the others.
  Years that work: 1990 for the second generation, 2010 for the third and for trains, 2060 for 6 to 9.
- `FLEET=13 TOWN=150 [SNOW=100]` grows a city (`CLIMATE=arctic SNOW=100`: all in snow), `FLEET=13 INDUSTRY=n` builds one industry of every kind from number n on; `WARM=0` shows them
  under construction. Some kinds refuse to stand together, so use several n (1, 2, 5, 10).
- `FLEET=13 TREES=2` plants trees everywhere, also with `CLIMATE=toyland`. `PARAMS="0 0 ..."` sets the parameters of the set (number 22, counted from 0,
  is the arctic trees: 3 gives Toyland trees, `SNOW=100` their snowy version).
- `FLEET=16` builds a waterside (locks, docks, aqueduct, buoy, tunnels, waypoints, all depots but trams; temperate and arctic; on a tropical map a town is in
  the way), `FLEET=17 TOWN=100` road works.
- `FLEET=18 NEWGRF=~/slopengfx2/keep/ogfx2_trams.grf` tram depots (`make newgrf/ogfx2_trams.grf` builds that file). `SEA=1` floods the map, for the oil rig.
  `DESERT=0..100` for the tropical climate (0 for rainforest), `ONLY=1` builds just industry number `INDUSTRY`.
- `DISASTERS=3 FLEET=13` shows a disaster: `disasters.py` sets the countdown in the save to one day and moves the view to the vehicle. `DICE=n` for others. Years:
  1935 zeppelin, 1945 small UFO, 1985 fighter (`INDUSTRY=8`), 1995 helicopter (`INDUSTRY=6`), 2020 big UFO (`FLEET=5`), 1950 and 1990 submarines (`SEA=1`).
- `title.sh OUTDIR [GUI_SCALE]` takes a picture of the title screen. It shows 1x, or 2x and 4x with an interface size of 200 and 400.
- `COLOUR` is an OpenTTD colour number (0 dark blue, 4 red). Shoot once in red: it shows pixels off the company ramp.

Results so far are in `slop/docs/results/`.
