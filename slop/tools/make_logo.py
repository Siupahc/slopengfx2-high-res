#!/usr/bin/env python3
"""The name of the set on the title screen: "SLOPenGFX2" where upstream's logo says "OpenGFX2".

Usage: python3 slop/tools/make_logo.py [--board OUT.png]
Writes graphics/icons/{1,2,4}/title_letters_slop_32bpp.png with the last letter of the logo, a D with the name under it.
Everything but the S, the L and the taller P is copied from upstream's title_letters_alt sheets, which stay as they are.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ICONS = Path(__file__).resolve().parents[2] / "graphics/icons"
BLUE, WHITE = (0, 0, 255), (255, 255, 255)
GOLD, LIGHT, BROWN = (252, 176, 48), (252, 196, 100), (104, 64, 24)
SHADOW = {1: (0, 0, 0), 2: (0, 0, 0), 4: (16, 16, 16)}
X, Y, W, H = 106, 62, 43, 49  # upstream's cell of the D, in 1x pixels
TOP = 42                      # first row of the name in that cell
MORE = 9                      # the name gets this much longer, to the left
PLACES = {"S": 0, "L": 5, "P": 14}
PEN = {"a": BROWN, "b": GOLD, "c": LIGHT}
SMALL = {  # 1x, by hand
    "S": ("abba", "b..a", "bca.", ".abb", "a..b", "abba"),
    "L": ("b..", "b..", "c..", "b..", "b..", "bbb"),
    "P": ("bba", "b.b", "b.b", "cba", "b..", "b.."),
}


def lines(letter):
    """Middle of the pen in 4x pixels, as points close together; the pen is 4 wide."""
    def arc(cx, cy, rx, ry, a, b):
        t = np.radians(np.linspace(a, b, 200))
        return np.stack([cx + rx * np.cos(t), cy - ry * np.sin(t)], 1)

    def line(x0, y0, x1, y1):
        return np.stack([np.linspace(x0, x1, 200), np.linspace(y0, y1, 200)], 1)
    if letter == "S":
        return np.vstack([arc(8, 7, 6, 5, 25, 270), arc(8, 17, 6, 5, 90, -155)])
    return np.vstack([line(2, 2, 6, 2), arc(6, 7.5, 5.5, 5.5, 90, -90), line(6, 13, 2, 13)])


def glyph(letter, z):
    """Letter as an image with alpha, 6 * z rows high."""
    if z == 1:
        out = np.zeros((6, len(SMALL[letter][0]), 4), np.uint8)
        for y, row in enumerate(SMALL[letter]):
            for x, c in enumerate(row):
                if c != ".":
                    out[y, x] = (*PEN[c], 255)
        return out
    big = np.zeros((24, 16), bool)
    if letter in "LP":
        big[:, :4] = True
    if letter == "L":
        big[20:, :12] = True
    else:
        yy, xx = np.mgrid[:24, :16] + .5
        p = lines(letter)
        big |= (np.hypot(xx[..., None] - p[:, 0], yy[..., None] - p[:, 1]).min(-1) <= 2.05)
    if z == 4:
        cover = big * 4
    else:
        cover = big.reshape(12, 2, 8, 2).sum((1, 3))
    out = np.zeros((*cover.shape, 4), np.uint8)
    out[cover >= 3] = (*GOLD, 255)
    out[cover == 2] = (*BROWN, 255)
    return out


def name(z):
    a = np.asarray(Image.open(ICONS / f"{z}/title_letters_alt_32bpp.png").convert("RGB"))
    old = a[Y * z:(Y + H) * z, X * z:(X + W) * z]
    new = np.full((H * z, (W + MORE) * z, 3), BLUE, np.uint8)
    new[:, MORE * z:] = old
    # the small p makes room for a tall one
    x = PLACES["P"] * z
    new[TOP * z:, x:x + 4 * z] = BLUE
    ink = np.zeros(new.shape[:2], bool)
    for letter, x in PLACES.items():
        g = glyph(letter, z)
        h, w = g.shape[:2]
        spot = new[TOP * z:TOP * z + h, x * z:x * z + w]
        spot[g[..., 3] > 0] = g[g[..., 3] > 0][:, :3]
        ink[TOP * z:TOP * z + h, x * z:x * z + w] |= g[..., 3] > 0
    # the shadow falls to the lower right, but never on a letter
    dark = np.zeros_like(ink)
    for d in range(1, z + 1):
        dark[d:, d:] |= ink[:-d, :-d]
    new[dark & (new == BLUE).all(-1)] = SHADOW[z]
    return new


def main():
    made = {}
    for z in (1, 2, 4):
        cell = name(z)
        sheet = np.full((cell.shape[0] + 2 * z, cell.shape[1] + 2 * z, 3), WHITE, np.uint8)
        sheet[z:-z, z:-z] = cell
        Image.fromarray(sheet).save(ICONS / f"{z}/title_letters_slop_32bpp.png")
        made[z] = cell
    if "--board" in sys.argv:
        rows = []
        for z, cell in made.items():
            a = np.asarray(Image.open(ICONS / f"{z}/title_letters_alt_32bpp.png").convert("RGB"))[Y * z:(Y + H) * z, X * z:(X + W) * z]
            a = np.pad(a, ((0, 0), (MORE * z, 0), (0, 0)))
            a[:, :MORE * z] = BLUE
            both = np.hstack([a, cell]).copy()
            both[(both == BLUE).all(-1)] = (92, 132, 72)
            rows.append(both.repeat(12 // z, 0).repeat(12 // z, 1))
        Image.fromarray(np.vstack(rows)).save(sys.argv[sys.argv.index("--board") + 1])


if __name__ == "__main__":
    main()
