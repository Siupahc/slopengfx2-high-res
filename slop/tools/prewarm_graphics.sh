#!/bin/bash
# Speeds up a first build. generate_graphics.py converts one folder after the other, in plain Python.
# This runs upstream's own converter on all source folders at once; make then skips what is up to date.
# Usage: prewarm_graphics.sh BUILD_DIR   (start it before make, or next to a running one)
cd "$1/graphics" || exit 1
find . -name '*_32bpp.png' -not -path '*/pygen/*' -printf '%h\n' | sort -u |
	xargs -P 12 -I{} python3 -c 'import sys; sys.path.insert(0, "."); from custom_dither import custom_dither_directory as d; d(sys.argv[1])' {}
