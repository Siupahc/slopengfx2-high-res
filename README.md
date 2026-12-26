# SLOPenGFX 2 High Res

**An unofficial, AI-made filler for [OpenGFX2](https://github.com/OpenTTD/OpenGFX2)**, the graphics base set for
[OpenTTD](https://github.com/OpenTTD/OpenTTD) by Zephyris and contributors.

"OpenGFX2 High Def" has beautiful art for 4x zoom, drawn by hand, but it is not finished: many vehicles and buildings only exist
at 1x and turn into large pixels when you zoom in. This fork fills those gaps with sprites made by an AI (Claude), so that the
game looks even at 4x **until the real team gets there**.

- The team's art always wins. As soon as OpenGFX2 has a 4x sprite of its own, it replaces ours in the next version here.
- The 1x sprites are never touched. They are the reference that ours have to match.
- This is not a redesign, and it is not endorsed by the OpenGFX2 team or by OpenTTD. The name says what it is.

**If you like what you see, the credit belongs to [OpenGFX2](https://github.com/OpenTTD/OpenGFX2).** Go there for the real thing,
and please do not report problems with our sprites to them, open an issue on [this repository](https://github.com/Siupahc/slopengfx2-high-res/issues) instead.

![1x sprites of OpenGFX2 next to the 4x sprites of this fork](slop/gallery/poster.webp)

**[See every sprite this fork adds, 1x above 4x](slop/gallery/README.md)**

## In the game

Left: OpenGFX2 High Def. Right: the same place with this set. What looks sharp on both sides is the team's own work.

![A town](slop/gallery/ingame-town.webp)
![A power station and oil wells](slop/gallery/ingame-industry.webp)
![An airport](slop/gallery/ingame-airport.webp)

## Who drew what

Sprites at 4x zoom, counted once each:

<!-- counts -->
| | Drawn by the OpenGFX2 team | AI filler | Still 1x |
|---|---:|---:|---:|
| Lorries, buses and trams | 296 | 616 | 0 |
| Trains | 320 | 200 | 0 |
| Ships | 0 | 32 | 1 |
| Aircraft and disasters | 0 | 183 | 0 |
| Airports | 31 | 23 | 0 |
| Industries | 49 | 314 | 0 |
| Houses, headquarters and objects | 97 | 268 | 0 |
| Smoke, explosions and effects | 28 | 54 | 2 |
| Trees | 476 | 0 | 1 |
| Signals | 112 | 176 | 0 |
| Depots, docks, canals and bridges | 1563 | 145 | 68 |
| Terrain and water | 4081 | 4 | 0 |
| User interface | 104 | 0 | 805 |
| Toyland | 2046 | 215 | 573 |
| **All** | **9203** | **2230** | **1450** |
<!-- /counts -->

"Still 1x" are nearly all icons of the user interface and the Toyland climate, which are out of scope for now, plus a few empty sprites.

## Install

1. Download the `.tar` file from the [releases](https://github.com/Siupahc/slopengfx2-high-res/releases). Do not unpack it.
2. Put it into the `baseset` folder of your OpenTTD folder (on Windows: `Documents\OpenTTD\baseset`).
3. Start OpenTTD, go to *Game Options > Graphics* and choose *SLOPenGFX 2 High Res*.
4. To see the difference, zoom in all the way. If the game stops before 4x, change *Maximum zoom in level* and *Highest resolution
   sprites to use* in the settings.

It is a complete set: you do not need OpenGFX2 as well. If you have both, they do not get in each other's way, and you can switch between
them in the main menu. It works with every savegame and server, needs about 450 MB on disk, and was made and tested with OpenTTD 16.

## How the sprites are made

By programs, not by an image generator. An AI wrote small Python programs that describe each vehicle or building as a few simple
shapes, and paint them with the palette, the light and the habits of the original 4x art: flat bands of colour, thin dark
outlines, no blur. Measures and colours are read off the 1x sprites. Buildings are then coloured by the project's own
scripts. A person looked at the results, in boards and in the running game, and sent many of them back.

It is still filler. Details that 1x does not show are guesses, some shapes are simpler than a person would draw them, and the far future
aircraft and the disasters are the weakest.

The programs are in [`slop/`](slop), with notes in [`CLAUDE.md`](CLAUDE.md).

## How it stays up to date

Once a week, [`sync_upstream.py`](slop/release/sync_upstream.py) looks at OpenGFX2. If there is news, it takes it in, removes every sprite
of ours that the team has drawn in the meantime, builds the set and proposes a new version with a picture of what changed. A person
reads that before it is released. See the [changelog](slop/CHANGELOG.md).

## Build it yourself

You need Linux or WSL with git-lfs, make, Python 3.12 or newer and network access. The first build takes hours, later ones minutes.

    pip install -r slop/release/requirements.txt
    bash slop/release/build.sh

The result is in `dist/`. More about the build: [building OpenGFX2](docs/building-opengfx2.md).

## Licence and credits

GPL version 2 or later, like OpenGFX2; see [LICENSE](LICENSE). The authors of OpenGFX2 and OpenGFX are listed in [credits.md](credits.md), and
the original README is kept [here](docs/README-OpenGFX2.md). This fork changes the sprites and code named in [slop/CHANGES.md](slop/CHANGES.md).
