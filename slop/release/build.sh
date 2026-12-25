#!/bin/bash
# Builds our base set from this checkout into dist/. Needs git-lfs, make and the Python packages in requirements.txt.
# The first build takes hours, because it colours thousands of sprites; later ones only do what changed.
set -euo pipefail
cd "$(dirname "$0")/../.."
grfs=(ogfx21_base ogfx2c_arctic ogfx2h_tropical ogfx2t_toyland ogfx2i_logos ogfx2e_extra)
[ -n "$(ls graphics/vehicles/64/*_8bpp.png 2>/dev/null)" ] || bash slop/tools/prewarm_graphics.sh "$PWD" > /dev/null 2>&1 || true
# "32ez" is 4x in 32bpp. Upstream has a branch that makes its High Def set in 8bpp, where the makefile only knows "8ez".
kind=32ez; grep -q '^baseset/%_32ez\.grf:' makefile || kind=8ez
rm -f baseset/*ez.grf baseset/*ez.md5  # package.py takes what is there
make $(printf "baseset/%s_$kind.grf " "${grfs[@]}")
python3 slop/release/package.py .
