#!/usr/bin/env python3
"""Trial, not part of the set yet: three temperate diesels at 4x, on upstream's own 4x roofs and bogies.

Usage: python slop/tools/trial_trains.py OUT.png [--fit]
Draws a board: upstream's 4x Dash as the yardstick, then each engine at 1x and at 4x.
"""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "slop/tools"), str(ROOT / "slop/models")]
import spritekit as kit  # noqa: E402
# Trains use the whole orange range of the palette.
kit.RAMPS["yellow"] = [(68, 24, 0), (96, 44, 4), (128, 68, 8), (156, 96, 16), (184, 120, 24), (212, 156, 32), (232, 184, 16), (252, 212, 0), (252, 248, 128)]
kit.LIGHT["yellow"] = (1.5, 1.2, .1)
from spritekit import CELLS, Part, RAMP_IDS, ramp_values, render, solid, view_matrix  # noqa: E402
import trains  # noqa: E402

V = ROOT / "graphics/vehicles"
ONE, FOUR = (np.asarray(Image.open(V / f"{z}/rail_engines_temperate_32bpp.png").convert("RGB")).astype(int) for z in (64, 256))
DASH = 8
FIT = {  # from --fit, then the corners of views 1 and 3 measured on upstream's 4x coach
    0: {"ky": -.008, "oy": .108},
    1: {"kx": -.007, "ox": -.1, "ky": .003, "oy": -.1, "wx": -.04, "wy": -.02},
    2: {"oy": .3},
    3: {"kx": .003, "ox": -.03, "ky": .002, "oy": -.02, "wx": .028, "wy": -.014},
    4: {"oy": 1.162, "ky": -.012}}


def cell(row, view, z=1):
    x, w, h = CELLS[view]
    return (ONE if z == 1 else FOUR)[(1 + row * 24) * z:(1 + row * 24 + h) * z, x * z:(x + w) * z]


def filled(a):
    return ~(a == [0, 0, 255]).all(2)


def matrix(view, fit):
    if view > 4:
        fit = {k: -v if k in ("ox", "kx", "wy") else v for k, v in fit.items()}
    return view_matrix(view, trains.L, **fit)


def fit_view(view):
    """Projection of the box of a coach, fitted to upstream's own 4x coach."""
    a = cell(DASH, view, 4)
    want = filled(a)
    want[-8 if view in (0, 2, 4) else -4:] = False
    want = want[::2, ::2]
    parts = [Part(trains.hull(), solid("cc", 3))]
    big = [Part(trains.union(trains.hull(), trains.box(-1 if view != 3 else 0, 28 if view not in (1, 3) else 27, -2.2, 2.2, 1.4, 7.6), trains.box(1, 26, -3.6, 3.6, .6, 3)), solid("cc", 3))]

    def f(o):
        m = render(big, view, zoom=2, ss=1, matrix=matrix(view, o))[1]
        m[-4 if view in (0, 2, 4) else -2:] = False
        return (m & want).sum() / (m | want).sum()
    o = {"ox": -1.0} if view == 2 else {}
    best = start = f(o)
    moves = [{"oy": .5}, {"kz": .05, "oy": .25}]
    if view in (0, 4):
        moves += [{"ky": .02, "oy": -.27}]
    elif view == 2:
        moves += [{"ox": .5}, {"wy": .04}]
    else:
        s = -1 if view == 1 else 1
        moves += [{"ox": .5}, {"kx": .02, "ox": -.27, "ky": .01 * s, "oy": -.135 * s}, {"wx": .04 * -s, "wy": .02}]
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
    return view, start, best, {k: round(float(v), 3) for k, v in o.items()}


def paint_engine(row, view, m, details):
    trains.ROOF_DETAILS = details
    img, mask = render(trains.MODELS[row](view), view, matrix=m, guide=cell(row, view), follow=.5, long_roof=True, seed=60 + view, lift=.4)
    return img.astype(int), mask


def draw(args):
    row, view = args
    m = matrix(view, FIT[min(view, 8 - view)])
    img, mask = paint_engine(row, view, m, True)
    bare, _ = paint_engine(row, view, m, False)
    theirs = cell(DASH, view, 4)
    ramp, value = ramp_values(theirs)
    grey = RAMP_IDS.index("grey")

    def region(z0, z1, x0=0, x1=trains.L):
        """Where the box shows its roof, or parts below its floor."""
        def paint(p, n, v):
            c = trains.Canvas(p, "cc", 3)
            c.put((n[:, 2] > .55) & (p[:, 0] > x0) & (p[:, 0] < x1), "red", 3)
            return c.out()
        out, seen = render([Part(trains.intersect(trains.hull(), trains.box(-5, 40, -9, 9, z0, z1)), paint)], view, matrix=m, strokes=0, outline=0, ao=0, edge=0)
        return ramp_values(out)[0] == RAMP_IDS.index("red"), seen
    # Roof: upstream's own pixels wherever ours is a plain roof.
    roof, _ = region(0, 14, 4.2 if row == 4 else .8, 22.8 if row == 4 else 26.2)
    plain = roof & (img == bare).all(2) & (ramp_values(img)[0] == grey) & (ramp == grey) & (value < 7)
    img[plain] = theirs[plain]
    # Bogies and tanks: upstream's own pixels, below the floor of the box.
    _, body = region(2.35, 14)
    low = filled(theirs) & ~mask & ~body & (np.mgrid[0:mask.shape[0], 0:mask.shape[1]][0] > np.where(mask.any(0), mask.argmax(0), 999))
    under = theirs.copy()
    under[ramp == RAMP_IDS.index("cc")] = (32, 32, 32)
    under[ramp == RAMP_IDS.index("yellow")] = (32, 32, 32)
    img[low] = under[low]
    f = np.pad(filled(img), 1).astype(int)  # single pixels on top
    img[(f[1:-1, :-2] + f[1:-1, 2:] == 0) & filled(img)] = (0, 0, 255)
    return img.astype(np.uint8)


def board(cells, views, scale=4):
    grass = np.array((90, 140, 70))

    def strip(get):
        out = []
        for v in views:
            a = get(v)
            z = a.shape[1] // CELLS[v][1]
            a = np.kron(np.where(filled(a)[..., None], a, grass), np.ones((4 // z, 4 // z, 1)))
            t = np.full((94, a.shape[1] + 8, 3), grass)
            t[92 - a.shape[0]:92] = np.hstack([a, np.full((a.shape[0], 8, 3), grass)])
            out.append(t)
        return np.hstack(out)
    lines = [strip(lambda v: cell(DASH, v)), strip(lambda v: cell(DASH, v, 4))]
    for row in trains.MODELS:
        lines += [strip(lambda v: cell(row, v)), strip(lambda v: cells[row, v].astype(int))]
    return np.kron(np.vstack(lines), np.ones((scale, scale, 1))).astype(np.uint8)


if __name__ == "__main__":
    with Pool(12) as pool:
        if "--fit" in sys.argv:
            for v, a, b, o in pool.imap(fit_view, range(5)):
                print(f"    {v}: {o},  # {a:.3f} -> {b:.3f}")
            sys.exit()
        jobs = [(r, v) for r in trains.MODELS for v in range(4)]
        cells = dict(zip(jobs, pool.map(draw, jobs, 1)))
    Image.fromarray(board(cells, range(4))).save(sys.argv[1])
