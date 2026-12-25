#!/usr/bin/env python3
"""Add the 4x line after every 1x sprite line that uses a given sheet and has none yet.

Usage: python slop/tools/add_ez.py SHEET_NAME[=4X_NAME] ...     e.g. road_lorries_secondgeneration_arctic
Give 4X_NAME when our 4x sprites are in a sheet of another name, because upstream has a 4x sheet of that name already.
The 4x sheet must hold all sprites of that sheet that the pnml files use.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NAMES = dict((a.split("=") * 2)[:2] for a in sys.argv[1:])
for path in sorted((ROOT / "baseset/nml").rglob("*.pnml")):
    old = path.read_bytes().decode("utf-8")
    end = "\r\n" if "\r\n" in old else "\n"
    lines, out, added = old.split(end), [], 0
    for i, text in enumerate(lines):
        out.append(text)
        m = re.match(r'(?:base_graphics|replace)\s+(\w+)\(\s*\d+\s*,\s*"([^"]*/)64/(\w+)_8bpp\.png"\s*\)\s*\{\s*(\w+)\(([^)]*),\s*1\s*\)\s*\}', text)
        if not m or m[3] not in NAMES or i + 1 < len(lines) and lines[i + 1].startswith("#ez "):
            continue
        out.append(f'#ez alternative_sprites({m[1]}, ZOOM_LEVEL_IN_4X, BIT_DEPTH_8BPP, "{m[2]}256/{NAMES[m[3]]}_8bpp.png") {{ {m[4]}({m[5]}, 4) }}')
        added += 1
    if added:
        path.write_bytes(end.join(out).encode("utf-8"))
        print(path.relative_to(ROOT), added, "lines")
