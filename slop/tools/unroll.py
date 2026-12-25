#!/usr/bin/env python3
"""Reads the measures of a building off upstream's 1x shape: every wall flattened, one letter per pixel.

Usage: python slop/tools/unroll.py SHEET_1X CELL_X CELL_Y [WIDTH HEIGHT] [CORNER_X CORNER_Y]
Rows run upwards from the foot of the wall, equal rows are printed once. Left and right wall meet at the "|".
a A ^ alt walls (left, right, top), m M ~ main walls, r R = roof, w W g glass, b B * woodwork, i I ! metal, # base.
Without a corner, the lowest point of the building is taken.
"""
import math
import sys

import numpy as np
from PIL import Image

LETTER = {(104, 80, 44): "a", (152, 132, 92): "A", (184, 160, 120): "^", (100, 40, 20): "m", (140, 76, 64): "M", (160, 100, 96): "~", (64, 64, 64): "r",
          (116, 116, 116): "R", (148, 148, 148): "=", (64, 64, 100): "w", (100, 100, 136): "W", (132, 132, 164): "g", (20, 52, 124): "b",
          (40, 92, 164): "B", (56, 120, 188): "*", (60, 0, 0): "i", (92, 0, 0): "I", (128, 0, 0): "!", (0, 0, 0): "#", (16, 16, 16): "#", (0, 0, 255): " "}


def load(path, cx, cy, w=64, h=96):
    a = np.asarray(Image.open(path).convert("RGB"))[cy:cy + h, cx:cx + w]
    return [[LETTER.get(tuple(int(v) for v in p), "?") for p in row] for row in a]


def unroll(g, fx, fy, nl=None, nr=None, top=None):
    w, h = len(g[0]), len(g)
    nl, nr, top = nl or fx, nr or w - fx, top or fy
    rows = []
    for z in range(top):
        text = ""
        for x in range(max(fx - nl, 0), min(fx + nr, w)):
            y = fy + math.ceil((x + .5 - fx) * (.5 if x < fx else -.5)) - 1 - z
            text += ("|" if x == fx else "") + (g[y][x] if 0 <= y < h else " ")
        rows.append(text)
    while rows and not rows[-1].replace("|", "").strip():
        rows.pop()
    cut = min(len(r) - len(r.lstrip()) for r in rows)
    out, seen = [], {}
    for z, r in enumerate(rows):
        seen.setdefault(r[cut:].rstrip(), []).append(z)
    for r, zs in seen.items():
        runs, a = [], zs[0]
        for i, z in enumerate(zs):
            if i + 1 == len(zs) or zs[i + 1] != z + 1:
                runs.append(f"{a}-{z}" if z > a else str(a))
                a = zs[i + 1] if i + 1 < len(zs) else 0
        out.append((zs[0], f"{r}   z {','.join(runs)}"))
    return "\n".join(t for _, t in sorted(out, reverse=True))


def corner(g):
    """The lowest point: where left tones meet right tones."""
    rows = [y for y, r in enumerate(g) if "".join(r).strip()]
    y = rows[-1]
    xs = [x for x, c in enumerate(g[y]) if c != " "]
    return (min(xs) + max(xs) + 1) // 2, y + 1


if __name__ == "__main__":
    n = [int(v) for v in sys.argv[2:]]
    cell = load(sys.argv[1], n[0], n[1], *(n[2:4] or (64, 96)))
    fx, fy = n[4:6] if len(n) > 5 else corner(cell)
    print("corner", fx, fy)
    print(unroll(cell, fx, fy))
