#!/usr/bin/env python3
"""Add the 4x line after every 1x sprite line that uses a given sheet and has none yet.

Usage: python slop/tools/add_ez.py SHEET_NAME[=4X_NAME] ...     e.g. road_lorries_secondgeneration_arctic
Give 4X_NAME when our 4x sprites are in a sheet of another name, because upstream has a 4x sheet of that name already.
The 4x sheet must hold all sprites of that sheet that the pnml files use, or give SHEET_NAME@SPRITE,SPRITE... with the
names of the pnml sprites that it does hold, e.g. modernairport@spr2650,spr2659. The 32bpp line gets a 4x twin as well.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NAMES, ONLY = {}, {}
for argument in sys.argv[1:]:
    argument, _, only = argument.partition("@")
    name, _, big = argument.partition("=")
    NAMES[name], ONLY[name] = big or name, set(only.split(",")) - {""}
HEAD = re.compile(r'\s*(?:(?:base_graphics|replacenew|replace)\s+(\w+)\(\s*\w+|spriteset\s*\(\s*(\w+))\s*,\s*"([^"]*/)64/((?:\w+/)?)(\w+)_8bpp\.png"\s*(?:,\s*\d+\s*)?\)'
                  r'\s*\{\s*(\w+)\(((?:[^)]*,)?)\s*1\s*(,\s*\d+\s*)?\)\s*\}')  # template_house_1x1 has the height after the zoom
for path in sorted((ROOT / "baseset/nml").rglob("*.pnml")):
    if "toyland" in path.parent.name:
        continue  # Toyland stays as upstream left it
    old = path.read_bytes().decode("utf-8")
    end = "\r\n" if "\r\n" in old else "\n"
    lines, out, added = old.split(end), [], 0
    for i, text in enumerate(lines):
        out.append(text)
        m = HEAD.match(text)
        m = m and [m[0], m[1] or m[2], *m.groups()[2:]]  # a spriteset has its name inside the brackets
        if not m or m[4] not in NAMES or ONLY[m[4]] and m[1] not in ONLY[m[4]]:
            continue
        after = [s.strip() for s in lines[i + 1:i + 4]]
        if any(s.startswith("#ez ") and f"({m[1]}," in s for s in after):
            continue
        indent, name = text[:len(text) - len(text.lstrip())], NAMES[m[4]]
        out.append(f'{indent}#ez alternative_sprites({m[1]}, ZOOM_LEVEL_IN_4X, BIT_DEPTH_8BPP, "{m[2]}256/{m[3]}{name}_8bpp.png") {{ {m[5]}({m[6]}{" " if m[6] else ""}4{(m[7] or "").rstrip()}) }}')
        added += 1
        deep = after[0] if after else ""
        if deep.startswith("#32 ") and "ZOOM_LEVEL_NORMAL" in deep and "/64/" in deep:
            deep = deep.replace("#32 ", "#32 #ez ", 1).replace("ZOOM_LEVEL_NORMAL", "ZOOM_LEVEL_IN_4X").replace("/64/", "/256/").replace(m[4] + "_", name + "_")
            out.append(indent + re.sub(r"\b1(\s*,\s*\d+)?\s*\)\s*\}" if m[7] else r"\b1()\s*\)\s*\}", r"4\1) }", deep))
            added += 1
    if added:
        path.write_bytes(end.join(out).encode("utf-8"))
        print(path.relative_to(ROOT), added, "lines")
