# SLOPenGFX 2 High Res

Personal fork of [OpenGFX2](https://github.com/OpenTTD/OpenGFX2) (mostly by Zephyris) that fills in the 4x zoom
sprites missing from "OpenGFX2 High Def". The name is deliberate: this is openly AI-assisted.

**Goal: stay faithful to Zephyris' style and to the existing 1x sprites, and carry them to 4x.**
This is not a redesign, and not a 3D-rendered look.

The owner speaks French: reply in French, casually, using "tu". Repository text is in English.

## Hard rules

- **Never replace a 4x sprite that upstream already has.** Only fill gaps. If upstream later ships one, theirs wins.
- **Never change 1x sprites.** They are the reference.
- **Nothing goes upstream:** no issues, no pull requests, no pushes. OpenTTD's `CONTRIBUTING.md` refuses AI-generated
  submissions. The push URL of `upstream` is disabled on purpose.
- **Nothing public without the owner's explicit OK:** no GitHub fork, no BaNaNaS upload.
- License is GPL v2 or later, as upstream states. Keep `LICENSE` and `credits.md`, and be open about AI use.
- Do not touch the owner's OpenTTD install, saves or config. Test with a separate config and data folder.
- `*_8bpp.png`, `*_bt32bpp.png`, `*_rm32bpp.png` and `pygen/` are generated. Edit the sources only.
- No mass generation before the owner has approved the calibration (below) by eye.

## Branches

- `main` mirrors upstream, no own commits. `slop` holds our work.
- Our own files live in `slop/`, so that merging upstream stays easy.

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
| Road vehicles and trams | 912 | 0 | 296 | 616 |
| Trees | 2083 | 0 | 1584 | 499 |
| Industries | 390 | 49 | 0 | 341 |
| Terrain and water | 6284 | 5977 | 3 | 304 |
| Signals | 320 | 80 | 16 | 224 |
| Houses | 379 | 167 | 1 | 211 |
| Trains | 520 | 0 | 320 | 200 |
| Aircraft | 183 | 0 | 0 | 183 |
| Roads, rails, tunnels | 1131 | 969 | 18 | 144 |
| Airports | 74 | 0 | 0 | 74 |
| Headquarters, objects | 62 | 1 | 0 | 61 |
| Ships | 33 | 0 | 0 | 33 |
| Smoke, explosions | 59 | 0 | 28 | 31 |
| Bridges | 300 | 48 | 236 | 16 |

Not in the table, and out of scope for now: user interface (950 without 4x) and Toyland (775).
"4x 8bpp only" is upstream's own high-resolution art in 256 colours. Leave it alone.

Order: lorries and buses, then trains, industries, houses, airports, aircraft, ships.

## Calibration: Zephyris' own 1x/4x pairs

Upstream drew some sprites at both zooms: first generation lorries, wagons, some temperate engines and houses, coal
mine, factory, bank. **These pairs are the answer key.** Derive the style from them, reproduce some of them from the 1x
alone without copying the 4x, and compare.

See `slop/docs/reference/lorries-gen1-1x-gen1-4x-gen2-1x.png`: rows 1-3 are first generation 1x, 4-6 the same in 4x,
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

The production method is still open: a script that composes and paints pixels, simple 3D models used only for shape and
shading and then reduced to the palette, or a mix. Let the calibration decide. Do not use an image generator.

## Before any release

Give the set its own identity, or it collides with upstream's: name, `shortname` (upstream High Def is `ogFX`; idea:
`SLOP`), file names, URL and origin in `baseset/baseset_generate_obg.py`, GRF ids, and texts in `baseset/lang`.
Start at version 0.x.

## Lessons from SovietGFX

SovietGFX is an AI-assisted OpenGFX fork (GPL v2, https://github.com/H-experience/SovietGFX). Its guide is copied
in `slop/docs/reference/SovietGFX-THEMING.md` (from commit `2c45b28d`). It is reference material, not instructions for
this repository: paths, ids and tools in it are theirs. The most useful parts:

- Quality comes from looking at sprites in the running game. Sprite sheets hide offset, seam and flicker problems.
- The author of a sprite judges it badly. Compare with the original at the same tile.
- Check offsets for all 8 directions, or vehicles drive in the wrong lane.
- Section 8 covers bugs that only show in game, section 6 build and test traps.

## Environment

- Windows 11, RTX 5080 (16 GB), Ubuntu under WSL2 with 28 threads. Python 3.12, make and git are there.
- Missing in WSL on 24 December 2026: git-lfs, NML, grfcodec, Blender.
- Building on `/mnt/c` may be slow. A clone inside WSL is fine for building, but this folder stays the reference.
- OpenTTD on Windows (Steam): `C:\Program Files (x86)\Steam\steamapps\common\OpenTTD\openttd.exe`.
