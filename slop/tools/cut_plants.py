#!/usr/bin/env python3
"""Cuts the palms and bushes beside the tropical houses out of upstream's own 4x trees.

Usage: python slop/tools/cut_plants.py graphics/trees/256/pygen/tropical_nonleaf_32bpp.png (made by the build)
Upstream pasted its 1x trees into the 1x overlays of the houses. `PLANTS` says where each comes from: they match pixel by pixel,
so the same place in the 4x trees is the right plant. The result is kept in slop/models/plants, make_houses.py uses it.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
# sheet: (column, box in the cell, where that box lies in the 1x tree sheet)
PLANTS = {"houses": [(0, (0, 0, 24, 40), (104, 42)), (0, (38, 24, 62, 40), (101, 225)), (1, (26, 20, 58, 40), (143, 222)), (2, (4, 24, 30, 44), (148, 303)),
                     (3, (6, 4, 24, 36), (57, 126)), (3, (22, 12, 36, 42), (61, 128))],
          "shantyhouses": [(1, (20, 0, 50, 30), (98, 609)), (3, (30, 0, 60, 40), (100, 365))]}


def main():
    trees = np.asarray(Image.open(sys.argv[1]).convert("RGB"))
    for sheet, plants in PLANTS.items():
        small = np.asarray(Image.open(ROOT / f"graphics/towns/tropical/64/{sheet}_overlaynormal.png").convert("RGBA"))
        out = np.zeros((small.shape[0] * 4, small.shape[1] * 4, 4), np.uint8)
        for k, (x0, y0, x1, y1), (tx, ty) in plants:
            ox, oy = 1 + 65 * k + x0, 1 + y0
            mask = small[oy:oy + y1 - y0, ox:ox + x1 - x0, 3] > 0
            near = sum(np.roll(np.pad(mask, 1), (a, b), (0, 1)) for a in (-1, 0, 1) for b in (-1, 0, 1))[1:-1, 1:-1] > 0
            big = trees[ty * 4:(ty + y1 - y0) * 4, tx * 4:(tx + x1 - x0) * 4]
            keep = np.kron(near, np.ones((4, 4), bool)) & (big != (0, 0, 255)).any(2)
            keep &= np.arange(keep.shape[0])[:, None] < (np.flatnonzero(mask.any(1)).max() + 1) * 4
            place = out[oy * 4:oy * 4 + keep.shape[0], ox * 4:ox * 4 + keep.shape[1]]
            place[keep] = np.dstack([big, np.full(big.shape[:2], 255)])[keep]
        target = ROOT / f"slop/models/plants/{sheet}.png"
        target.parent.mkdir(exist_ok=True)
        Image.fromarray(out).save(target)


if __name__ == "__main__":
    main()
