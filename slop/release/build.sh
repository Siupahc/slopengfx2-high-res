#!/bin/bash
# Builds our base set from this checkout into dist/. Needs git-lfs, make and the Python packages in requirements.txt.
# The first build takes hours, because it colours thousands of sprites; later ones only do what changed.
set -euo pipefail
cd "$(dirname "$0")/../.."
grfs=(ogfx21_base ogfx2c_arctic ogfx2h_tropical ogfx2t_toyland ogfx2i_logos ogfx2e_extra)
[ -n "$(ls graphics/vehicles/64/*_8bpp.png 2>/dev/null)" ] || bash slop/tools/prewarm_graphics.sh "$PWD" > /dev/null 2>&1 || true
make $(printf 'baseset/%s_32ez.grf ' "${grfs[@]}")
python3 slop/release/package.py .
