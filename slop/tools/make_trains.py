#!/usr/bin/env python3
"""The temperate engines that upstream has not drawn at 4x: steam, diesel, electric, monorail and maglev.

Usage: python slop/tools/make_trains.py                      writes the sheets in graphics/vehicles/256
       python slop/tools/make_trains.py --board OUT.png      also draws 1x and 4x of everything, under upstream's Dash
Upstream's own 4x sheet rail_engines_temperate stays as it is, so our rail engines go to rail_engines_temperate_slop.
"""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "slop/tools"), str(ROOT / "slop/models")]
import engines  # noqa: E402
import steam  # noqa: E402
import upstream  # noqa: E402
from pixelkit import BLANK, CELLS  # noqa: E402

V = ROOT / "graphics/vehicles"
SHEETS = {"rail": ("rail_engines_temperate", "rail_engines_temperate_slop"), "mono": ("monorail_engines",) * 2, "maglev": ("maglev_engines",) * 2}
MODELS = {**engines.ENGINES, **steam.STEAM}
FOUR_VIEWS = {("rail", 3), ("rail", 4), ("rail", 5), ("mono", 0), ("maglev", 0), ("maglev", 1)}  # same at both ends


def one(kind):
    return np.asarray(Image.open(V / f"64/{SHEETS[kind][0]}_32bpp.png").convert("RGB")).astype(int)


def cell(sheet, row, view, z):
    x, w, h = CELLS[view]
    return sheet[(1 + row * 24) * z:(1 + row * 24 + h) * z, x * z:(x + w) * z]


def draw(job):
    kind, row, view = job
    if (kind, row) == ("rail", upstream.A4) and view in (2, 6):  # upstream's own drawing
        return upstream.cell(upstream.A4, view).copy()
    return engines.finish(MODELS[kind, row](view))


def strip(cells):
    out = []
    for a in cells:
        t = np.tile(BLANK, (94, a.shape[1] + 6, 1))
        t[93 - a.shape[0]:93, 3:-3] = a
        out.append(t)
    return np.hstack(out)


def board(done, out, zoom=3):
    rows = [strip([upstream.cell(upstream.DASH, v) for v in range(8)])]
    for kind, row in sorted(MODELS, key=lambda k: (list(SHEETS).index(k[0]), k[1])):
        views = range(4) if (kind, row) in FOUR_VIEWS else range(8)
        small = strip([np.kron(cell(one(kind), row, v, 1), np.ones((4, 4, 1), int)) for v in views])
        big = strip([done[kind, row, v] for v in views])
        rows += [np.hstack([small, big])] if len(views) == 4 else [small, big]
    wide = max(r.shape[1] for r in rows)
    img = np.vstack([np.hstack([r, np.tile(BLANK, (94, wide - r.shape[1], 1))]) for r in rows])
    img = np.where((img == BLANK).all(2)[..., None], (90, 140, 70), img)
    Image.fromarray(np.kron(img, np.ones((zoom, zoom, 1))).astype(np.uint8)).save(out)


if __name__ == "__main__":
    jobs = [(k, r, v) for k, r in MODELS for v in (range(4) if (k, r) in FOUR_VIEWS else range(8))]
    with Pool(12) as pool:
        done = dict(zip(jobs, pool.map(draw, jobs, 1)))
    for kind, (_, name) in SHEETS.items():
        sheet = np.kron(one(kind), np.ones((4, 4, 1), int))
        for (k, row, view), img in done.items():
            if k == kind:
                cell(sheet, row, view, 4)[...] = img
        if kind == "rail":  # nothing of upstream's 4x sheet in ours, apart from the two A4 views
            for row in (upstream.SH125, upstream.DASH):
                for view in range(8):
                    cell(sheet, row, view, 4)[...] = BLANK
        Image.fromarray(sheet.astype(np.uint8)).save(V / f"256/{name}_32bpp.png")
    if "--board" in sys.argv:
        board(done, sys.argv[sys.argv.index("--board") + 1])
