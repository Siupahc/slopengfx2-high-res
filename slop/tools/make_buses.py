#!/usr/bin/env python3
"""The three buses at 4x, drawn from scratch: upstream has no 4x bus to start from.

Usage: python slop/tools/make_buses.py [--fit]
Writes graphics/vehicles/256/road_buses_32bpp.png. --fit prints projections fitted to the 1x silhouettes, for FIT.
"""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "slop/tools"), str(ROOT / "slop/models")]
from spritekit import CELLS, render, view_matrix  # noqa: E402
import road_buses as buses  # noqa: E402

V = ROOT / "graphics/vehicles"
ONE = np.asarray(Image.open(V / "64/road_buses_32bpp.png").convert("RGB")).astype(int)
# Row of the sheet, generation.
ROWS = {0: 1, 1: 2, 2: 3}
FIT = {  # views 1 and 3 from --fit, the straight ones kept on whole pixels
    0: {0: {"ky": -0.03, "kz": 0.05, "oy": 0.3},
        1: {"oy": -0.358, "kx": 0.02, "ox": 0.016, "ky": -0.01, "wx": 0.095, "wy": 0.048},
        2: {"wy": -0.043, "oy": 0.1},
        3: {"oy": -0.64, "kx": 0.02, "ox": -0.58, "ky": 0.01, "wx": -0.098, "wy": 0.049},
        4: {"kz": 0.15, "oy": 0.77}},
    1: {0: {"ky": -0.03, "kz": 0.05, "oy": 0.3},
        1: {"oy": -0.096, "kx": 0.008, "ox": -0.004, "ky": -0.004, "wx": 0.054, "wy": 0.027, "kz": -0.048},
        2: {"wy": 0.024, "oy": -0.05},
        3: {"oy": -0.622, "kx": 0.033, "ox": -0.459, "ky": 0.016, "wx": -0.069, "wy": 0.034},
        4: {"kz": 0.15, "oy": 0.21}},
    2: {0: {"kz": 0.05, "oy": 0.4},
        1: {"oy": -0.289, "kz": -0.091, "wx": 0.014, "wy": 0.007},
        2: {},
        3: {"oy": -0.218, "kz": -0.13, "ox": -0.241, "kx": 0.007, "ky": 0.004, "wx": -0.005, "wy": 0.003},
        4: {"kz": 0.13, "oy": 0.7}}}
# Steps lighter, so that a bus is on average as light as at 1x.
LIFT = {0: {1: 0.5, 2: 0.55, 3: 0.4, 5: 0.7, 6: 0.6, 7: 0.3}, 1: {1: 0.55, 2: 0.5, 3: 0.35, 5: 0.6, 6: 0.5, 7: 0.4}, 2: {1: 0.3, 2: 0.5, 3: 0.4, 5: 0.5, 6: 0.5, 7: 0.45}}
# Wheel centres in the 1x cells: rear, front. In the diagonal views the three buses share them with the lorries.
AXLES = {r: {1: [(10.85, 16.1), (18.85, 12.1)], 2: [(8.4, 13.4), (front, 13.4)], 3: [(4.6, 13.0), (12.6, 17.0)]}
         for r, front in ((0, 26.4), (1, 25.4), (2, 24.4))}


def cell(row, view, sheet=ONE, z=1):
    x, w, h = CELLS[view]
    return sheet[(1 + row * 24) * z:(1 + row * 24 + h) * z, x * z:(x + w) * z]


def layer(row, view, fit, **kw):
    # Fits are stored for views 0-4; a mirror image turns some signs around.
    if view > 4:
        fit = {k: -v if k in ("ox", "kx", "wy") else v for k, v in fit.items()}
    return render(buses.bus(ROWS[row], view), view, matrix=view_matrix(view, buses.LENGTH[ROWS[row]], **fit), **kw)


def fit_of(row, view):
    return FIT.get(row, {}).get(min(view, 8 - view), {})


# Centre and radii of the front wheel of upstream's 4x lorries, in 1x pixels of the cell.
WHEEL = {1: (18.85, 12.1, 1.75, 2.15), 2: (26.4, 13.4, 1.85, 1.8), 3: (12.6, 17.0, 1.55, 2.05)}
LORRY = np.asarray(Image.open(V / "256/road_lorries_firstgeneration_32bpp.png").convert("RGB")).astype(int)


def stamp_wheels(img, row, view):
    """Upstream's own 4x wheels, at the axles of the bus."""
    old = cell(0, view, LORRY, 4)
    cx, cy, rx, ry = WHEEL[min(view, 8 - view)]
    if view > 4:
        cx = CELLS[view][1] - cx
    h, w = old.shape[:2]
    y, x = np.mgrid[0:h, 0:w]
    tyre = (((x + .5) / 4 - cx) / rx) ** 2 + (((y + .5) / 4 - cy) / ry) ** 2 <= 1
    tyre &= (old.max(2) == old.min(2))
    for ax, ay in AXLES[row][min(view, 8 - view)]:
        if view > 4:
            ax = CELLS[view][1] - ax
        dx, dy = int(round((ax - cx) * 4)), int(round((ay - cy) * 4))
        for v, u in zip(*np.where(tyre)):
            if 0 <= v + dy < h and 0 <= u + dx < w:
                img[v + dy, u + dx] = old[v, u]


def draw(args):
    row, view = args
    img = layer(row, view, fit_of(row, view), seed=40 + min(view, 8 - view), guide=cell(row, view), follow=.6,
                lift=LIFT.get(row, {}).get(view, 0), long_roof=True, strokes=.42)[0]
    if view not in (0, 4):
        stamp_wheels(img, row, view)
    solid = np.pad(~(img == [0, 0, 255]).all(2), 1).astype(int)  # no single pixels on top of the roof
    img[(solid[1:-1, :-2] + solid[1:-1, 2:] == 0) & (solid[1:-1, 1:-1] > 0)] = (0, 0, 255)
    return img


def fit_view(args):
    row, view = args
    want = np.kron(~(cell(row, view) == [0, 0, 255]).all(2), np.ones((2, 2))) > 0

    def f(o):
        m = layer(row, view, o, zoom=2, ss=1)[1]
        return (m & want).sum() / (m | want).sum()
    o = {}
    best = start = f(o)
    moves = [{"oy": .5}, {"ky": .02, "oy": -.02 * 14}, {"kz": .05, "oy": .05 * 5}]
    if view in (1, 3):  # keep lengths and widths on the 2:1 lines
        s = -1 if view == 1 else 1
        moves = [{"oy": .5}, {"kz": .05, "oy": .05 * 5}, {"ox": .5}, {"kx": .02, "ox": -.02 * 14, "ky": .01 * s, "oy": -.01 * 14 * s},
                 {"wx": .04 * -s, "wy": .02}]
    elif view == 2:
        moves += [{"ox": .5}, {"kx": .02, "ox": -.02 * 14}, {"wx": .04}, {"wy": .04}]
    size = 1.0
    for _ in range(6):
        for move in moves:
            for sign in (size, -size):
                while True:
                    n = dict(o)
                    for k, d in move.items():
                        n[k] = n.get(k, 0) + sign * d
                    v = f(n)
                    if v <= best + 1e-4:
                        break
                    o, best = n, v
        size *= .6
    return row, view, start, best, {k: round(float(v), 3) for k, v in o.items()}


if __name__ == "__main__":
    with Pool(12) as pool:
        if "--fit" in sys.argv:
            for row, view, a, b, o in pool.imap(fit_view, [(r, v) for r in ROWS for v in range(5)], 1):
                print(f"    {row} {view}: {o},  # {a:.3f} -> {b:.3f}", flush=True)
            sys.exit()
        jobs = [(r, v) for r in ROWS for v in range(8)]
        out = np.kron(ONE, np.ones((4, 4, 1))).astype(np.uint8)  # keeps the frame, every cell is replaced
        for (r, v), img in zip(jobs, pool.map(draw, jobs, 1)):
            cell(r, v, out, 4)[...] = img
        Image.fromarray(out).save(V / "256/road_buses_32bpp.png")
