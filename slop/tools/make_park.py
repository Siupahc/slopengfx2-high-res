#!/usr/bin/env python3
"""Makes the two temperate park tiles at 4x from upstream's own pieces.

Usage: python slop/tools/make_park.py TREES_64 TREES_256
The arguments are graphics/trees/{64,256}/pygen/temperate_32bpp.png, made by the build. The trees of the park are pixel by pixel
those of the tree sheet, so the 4x ones fit. The grass is upstream's 4x tile, with the light and shade of the 1x park.
Only the pond and the path are drawn: smooth outlines, the six water colours of the 1x.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom

ROOT = Path(__file__).resolve().parents[2]
TERRAIN = ROOT / "graphics/terrain"
# cell: (box of the tree in the sheet of the park, offset from there to the tree sheet)
TREES = [((3, 5, 29, 48), (145, 840)), ((46, 24, 64, 52), (14, 835)), ((93, 5, 128, 48), (5, 760))]
BLUE = (0, 0, 255)


def rgb(path):
    return np.asarray(Image.open(path).convert("RGB"))


def up(field, sigma=0.0):
    big = zoom(np.pad(field.astype(float), 4, mode="edge"), 4, order=3, grid_mode=True, mode="nearest")[16:-16, 16:-16]
    return gaussian_filter(big, sigma) if sigma else big


def spread(values, known, sigma):
    """Smooths `values`, taking only the known pixels into account."""
    return gaussian_filter(values.astype(float) * known, sigma) / np.maximum(gaussian_filter(known.astype(float), sigma), 1e-6)


def main():
    small, water = rgb(TERRAIN / "64/temperate_park_32bpp.png"), rgb(TERRAIN / "64/temperate_park_palmask.png")
    grass = [rgb(TERRAIN / f"{z}/temperate_groundtiles_32bpp.png") for z in (64, 256)]
    trees = [rgb(path) for path in sys.argv[1:3]]
    void = (small == BLUE).all(2) | (small == 255).all(2)
    tree = np.zeros(void.shape, bool)
    for (x0, y0, x1, y1), (dx, dy) in TREES:
        cut = trees[0][y0 + dy:y1 + dy, x0 + dx:x1 + dx]
        tree[y0:y1, x0:x1] |= (cut != BLUE).any(2) & (cut == small[y0:y1, x0:x1]).all(2)
    pond = ~((water == BLUE).all(2) | (water == 255).all(2))
    light = small.astype(float).sum(2)
    path = ~void & ~tree & ~pond & (np.ptp(small.astype(int), axis=2) < 14) & (light > 130)
    out, mask = np.full((264, 524, 3), 255, np.uint8), np.full((264, 524, 3), 255, np.uint8)
    for k in (0, 1):
        cell = (slice(1, 65), slice(1 + 65 * k, 65 + 65 * k))
        big = tuple(slice(s.start * 4, s.stop * 4) for s in cell)
        out[big], mask[big] = BLUE, BLUE
        below = slice(260, 263), big[1]  # the game reads three rows further than the cell
        out[below], mask[below] = BLUE, BLUE
        tile = [np.full((64 * z, 64 * z, 3), BLUE, np.uint8) for z in (1, 4)]
        tile[0][32:63], tile[1][128:255] = grass[0][1:32, 1:65], grass[1][4:131, 4:260]
        inside = [(t != BLUE).any(2) for t in tile]
        known = inside[0] & ~(void | tree | pond | path)[cell]
        ratio = np.where(known, light[cell] / np.maximum(tile[0].astype(float).sum(2), 1), 1)
        tone = up(spread(ratio, known, 0.8) if known.all() else np.where(known, spread(ratio, known, 0.7), spread(ratio, known, 2)))
        ground = tile[1] * np.clip(tone, 0.2, 2.2)[..., None]
        fine = tile[1].astype(float).sum(2)
        grain = fine / np.maximum(spread(fine, inside[1], 3), 1)
        # the path, a light line on one side and a dark one on the other as in 1x
        way = up(spread(path[cell], ~tree[cell], 0.55)) > 0.42
        if way.any():
            grey = up(np.where(path[cell], spread(light[cell], path[cell], 0.5), spread(light[cell], path[cell], 1.5))) / 3
            stone = np.round(grey * (1 + 0.75 * (grain - 1)) / 6) * 6
            ground = np.where(way[..., None], np.dstack([stone, stone, stone + 1]), ground)
        ground = np.clip(ground, 0, 254).astype(np.uint8)
        pool = up(gaussian_filter(pond[cell].astype(float), 0.7)) > 0.5
        if pool.any():
            shades = sorted({tuple(c) for c in small[pond].tolist()}, key=sum)
            y, x = np.mgrid[0:256, 0:256]
            wave = np.sin(x / 7.0 + 2.1 * np.sin(y / 3.0)) + np.sin((x + 1.5 * y) / 19.0) * 0.6 + np.sin(x / 11.0 - y / 2.3)
            level = np.clip((wave + 2.6) / 5.2 * len(shades), 0, len(shades) - 1).astype(int)
            ground[pool] = np.array(shades, np.uint8)[level[pool]]
        ground[~inside[1]] = BLUE
        out[big] = ground
        if pool.any():
            mask[big][pool & inside[1]] = out[big][pool & inside[1]]
    for (x0, y0, x1, y1), (dx, dy) in TREES:
        cut = trees[1][(y0 + dy) * 4:(y1 + dy) * 4, (x0 + dx) * 4:(x1 + dx) * 4]
        near = np.kron(gaussian_filter(tree[y0:y1, x0:x1].astype(float), 0.8) > 0.05, np.ones((4, 4))) > 0
        solid = (cut != BLUE).any(2) & (cut != 255).any(2) & near
        out[y0 * 4:y1 * 4, x0 * 4:x1 * 4][solid] = cut[solid]
        mask[y0 * 4:y1 * 4, x0 * 4:x1 * 4][solid] = BLUE
    Image.fromarray(out).save(TERRAIN / "256/temperate_park_32bpp.png")
    Image.fromarray(mask).save(TERRAIN / "256/temperate_park_palmask.png")


if __name__ == "__main__":
    main()
