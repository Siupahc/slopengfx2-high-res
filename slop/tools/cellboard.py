#!/usr/bin/env python3
"""Shared by make_ships.py and make_aircraft.py: square cells on a grid, 1x next to 4x, and the place of a drawing."""
import numpy as np
from PIL import Image

BLANK = np.array((0, 0, 255))


def cell(sheet, row, view, pitch, z):
    return sheet[(1 + row * pitch) * z:(row + 1) * pitch * z, (1 + view * pitch) * z:(view + 1) * pitch * z]


def filled(a):
    return ~(a == BLANK).all(-1)


def place(img, small, reach=48):
    """Move a 4x drawing to where the 1x sprite is: the shift, in 4x pixels, with the best overlap."""
    want, have = np.kron(filled(small), np.ones((4, 4))) > 0, filled(img)
    best, at = -1, (0, 0)
    for step, near in ((8, reach), (4, 8), (1, 4)):
        cy, cx = at
        for dy in range(cy - near, cy + near + 1, step):
            for dx in range(cx - near, cx + near + 1, step):
                m = np.roll(have, (dy, dx), (0, 1))
                v = (m & want).sum() / (m | want).sum()
                if v > best:
                    best, at = v, (dy, dx)
    return np.roll(img, at, (0, 1)), best, at


def strip(cells, ground, crop=None):
    out = np.hstack(cells)
    if crop:
        out = out[crop[0]:crop[1]]
    return np.where(filled(out)[..., None], out, ground)


def save(rows, out, zoom=1):
    wide = max(r.shape[1] for r in rows)
    img = np.vstack([np.pad(r, ((0, 0), (0, wide - r.shape[1]), (0, 0)), mode="edge") for r in rows])
    Image.fromarray(np.kron(img, np.ones((zoom, zoom, 1))).astype(np.uint8)).save(out)
