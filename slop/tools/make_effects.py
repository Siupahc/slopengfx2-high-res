#!/usr/bin/env python3
"""Small effects of the industries at 4x: smoke of the copper ore mine, sparks of the power station.

Both are a handful of loose pixels at 1x. A spark becomes a thin crooked line through the pixels that touch each other, a puff
of smoke a round one; every colour stays on its spot.
"""
from pathlib import Path

import numpy as np
from PIL import Image

FOLDER = Path(__file__).resolve().parents[2] / "graphics/effects"


def enlarge(name, radius, bridge):
    a = np.asarray(Image.open(FOLDER / f"64/{name}_32bpp.png").convert("RGB")).astype(int)
    h, w = a.shape[:2]
    white = (a >= 252).all(2)
    drawn = ~white & (a != (0, 0, 255)).any(2)
    out = np.kron(np.where(white[..., None], a, (0, 0, 255)), np.ones((4, 4, 1), int))
    y, x = np.mgrid[:h * 4, :w * 4] + .5
    best = np.full(out.shape[:2], 9.)
    for j, i in np.argwhere(drawn):
        cy, cx = j * 4 + 2, i * 4 + 2
        box = np.s_[max(cy - 10, 0):cy + 10, max(cx - 10, 0):cx + 10]
        shapes = [np.hypot(y[box] - cy, x[box] - cx) / radius]
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if (dy or dx) and drawn[j + dy, i + dx] and bridge:
                    t = np.clip(((y[box] - cy) * dy + (x[box] - cx) * dx) / (dy * dy + dx * dx) / 4, 0, .5)
                    shapes.append(np.hypot(y[box] - cy - t * dy * 4, x[box] - cx - t * dx * 4) / bridge)
        d = np.minimum.reduce(shapes)
        ok = (d < 1) & (d < best[box]) & (out[box] != 255).any(2)
        out[box][ok] = a[j, i]
        best[box] = np.where(ok, d, best[box])
    # The frame between the cells stays.
    frame = np.kron(white, np.ones((4, 4), bool))
    out[frame] = 255
    Image.fromarray(np.uint8(out)).save(FOLDER / f"256/{name}_32bpp.png")


enlarge("industries_powerstation_sparks", 1.7, 1.1)
enlarge("industries_copperoremine_smoke", 2.3, 2.1)
