#!/usr/bin/env python3
"""Enlarges a `*_tilemask.png`: which tile of a big building a pixel belongs to. Arguments: 1x masks. Writes the 4x ones.

Borders between two regions follow the outline of one of their tiles (31 rows at 1x, 127 at 4x), so they are drawn anew
from the exact 4x outline. A border that fits no tile is simply multiplied by 4, and reported.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image


def edges(x, x0, r0, zoom):
    """First and last row of a tile's flat outline in column x."""
    d = x - x0 * zoom
    d = np.minimum(d, 64 * zoom - 1 - d) // 2
    middle = r0 * zoom + 16 * zoom - 1
    return middle - d, middle + d


def enlarge(small):
    white, blue = (small >= 252).all(2), (small == (0, 0, 255)).all(2)
    number = small.astype(int) @ (65536, 256, 1)
    number[blue] = 0
    # Upstream uses white (252) as a tile too: only the frame at the borders of the image and between cells is no tile.
    frame = (small == 255).all(2)
    h, w = number.shape
    solid = white.all(0)
    frame |= white & (solid[None] | (np.arange(h) == 0)[:, None] | (np.arange(h) == h - 1)[:, None])
    number[frame] = -1
    tiles = {}
    for k in np.unique(number):
        if k > 0:
            ys, xs = np.where(number == k)
            tiles[k] = xs.min(), ys.max() - 30
    out, odd = np.kron(number, np.ones((4, 4), int)), 0
    for x in range(w):
        if (number[1:-1, x] <= 0).all():
            continue
        cuts = [1] + [y for y in range(2, h) if number[y, x] != number[y - 1, x]]
        for i in range(4):
            c = x * 4 + i
            # The rows of the lower frame belong to the cell: everything ends three rows further down.
            column, start, value = np.zeros(h * 4, int), 4, number[1, x]
            for y in cuts[1:]:
                a, b, at = number[y - 1, x], number[y, x], None
                if a > 0 and edges(x, *tiles[a], 1)[1] + 1 == y:
                    at = edges(c, *tiles[a], 4)[1] + 1
                elif b > 0 and edges(x, *tiles[b], 1)[0] == y:
                    at = edges(c, *tiles[b], 4)[0]
                else:
                    odd += a > 0 or b > 0
                    at = y * 4
                column[start:at], start, value = value, at, b
            column[start:] = max(value, 0)
            column[:4] = -1
            keep = out[:, c] >= 0
            keep[-4:-1] = True
            out[keep, c] = column[keep]
    rgb = np.stack([out >> 16 & 255, out >> 8 & 255, out & 255], 2)
    rgb[out == 0], rgb[out < 0] = (0, 0, 255), 255
    return rgb.astype(np.uint8), odd


def main():
    for name in sys.argv[1:]:
        source = Path(name)
        small = np.asarray(Image.open(source).convert("RGB"))
        big, odd = enlarge(small)
        same = (big == np.kron(small, np.ones((4, 4, 1), np.uint8))).all(2).mean()
        print(f"{source.name}: {same:.3f} as at 1x, {odd} columns of borders that follow no tile")
        target = source.parent.parent / "256" / source.name
        if "--check" in sys.argv or target.name == "2x1_hotel_tilemask.png" and "temperate" in str(target):
            theirs = np.asarray(Image.open(target).convert("RGB"))
            print("  upstream's own:", theirs.shape, big.shape, (theirs == big).all(2).mean())
        else:
            target.parent.mkdir(exist_ok=True)
            Image.fromarray(big).save(target)


if __name__ == "__main__":
    main()
