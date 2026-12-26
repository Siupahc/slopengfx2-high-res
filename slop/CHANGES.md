# What this fork changes in OpenGFX2

As the GPL asks, here are the changes to upstream's files. All of them were made since 24 December 2026, with AI (Claude Code).
The exact differences: `git diff $(cat slop/release/UPSTREAM) -- . ':!slop'`.

- **New images**: `graphics/**/256/`, 4x sprites for what had none. No image of upstream is changed. A few sheets whose upstream
  4x file is unfinished have a second one with `_slop` in its name.
- `baseset/nml/**/*.pnml`: `#ez` lines that use these images, some for finished 4x art of upstream that only lacked its line.
  Thirty blocks of Toyland also got the `#32` line for their 1x sprite that the other climates have: upstream's own image, in 32bpp instead of 8bpp.
- `baseset/nml/extra/extra-param-terrain.pnml`: seven `alternative_sprites` of the other Toyland terrain named the wrong block, so their 4x sprites
  were never used.
- `baseset/nml/extra/extra-openttd-gui.pnml`: the title screen says SLOPenGFX2 instead of OpenGFX2, with an image of our own
  (`title_letters_slop`, the only one that also changes what 1x shows).
- `templates/zoom-sensitive.pnml`: templates that passed a fixed zoom now pass on the real one.
- `graphics/generate_graphics.py`: our sheets, and the Toyland versions of the depots, in the lists for scale 4.
- `baseset/nml/extra/extra-header.pnml`, `baseset/lang/english.lng`: own identifier, name and description of the set.
- `credits.md`: a section about this fork.
- `README.md`, `CLAUDE.md`, `.github/`: our own. Upstream's README is in `docs/README-OpenGFX2.md`.
- `slop/`: everything else, our own.
