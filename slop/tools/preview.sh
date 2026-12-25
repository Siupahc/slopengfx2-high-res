#!/bin/bash
# Runs upstream's own colouring on a few 4x building sheets, without the build. Usage: preview.sh OUTDIR FOLDER/SHEET...
# FOLDER is towns/temperate, industries/arctic and so on. Writes OUTDIR/SHEET.png: 1x enlarged above, 4x below.
OUT=$1; shift
REPO=$(cd "$(dirname "$0")/../.." && pwd)
export PATH=~/slopengfx2/tools/venv/bin:$PATH PYTHONPATH=$REPO/graphics
mkdir -p "$OUT"
for item in "$@"; do (
  folder=${item%/*} sheet=${item##*/} climate=$(basename "${item%/*}")
  tmp=$(mktemp -d); cd "$tmp" || exit
  mkdir -p graphics/$folder/64 graphics/$folder/256
  cp -r "$REPO"/graphics/$(echo $folder | cut -d/ -f1)/textures graphics/$(echo $folder | cut -d/ -f1)/ 2>/dev/null
  for z in 64 256; do cp "$REPO"/graphics/$folder/$z/${sheet}_{shape,overlaynormal,overlayshading}.png graphics/$folder/$z/ 2>/dev/null; done
  cd graphics || exit
  python -c "
from towns.shapeproc import buildings_shapeproc as f
for z in (64, 256):
    f(z // 64, '$climate', '$SNOW' == '1', '$folder/%d' % z, False)
from PIL import Image
n = '${SNOW:+snow_}32bpp.png'
a, b = (Image.open('$folder/%d/pygen/${sheet}_' % z + n).convert('RGB') for z in (64, 256))
a = a.resize((a.width * 4, a.height * 4), 0)
o = Image.new('RGB', (a.width, a.height + b.height + 8)); o.paste(a, (0, 0)); o.paste(b, (0, a.height + 8))
o.save('$OUT/$sheet.png')" > log 2>&1 || tail -5 log
  rm -rf "$tmp"
) & done
wait
