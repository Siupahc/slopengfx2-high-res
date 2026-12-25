#!/usr/bin/env python3
"""The four ships at 4x, drawn from scratch: upstream has none.

Usage: python slop/tools/make_ships.py [--board OUT.png]
       python slop/tools/make_ships.py --look OUT.png ROW VIEWS    draws only those, enlarged, and writes no sheet
"""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "slop/tools"), str(ROOT / "slop/models")]
from cellboard import cell, filled, place, save, strip  # noqa: E402
import ships  # noqa: E402

V = ROOT / "graphics/vehicles"
PITCH = 97
ONE = np.asarray(Image.open(V / "64/water_32bpp.png").convert("RGB")).astype(int)


def draw(job):
    row, view = job
    return place(ships.SHIPS[row](view).image(), cell(ONE, row, view, PITCH, 1))


def board(done, out, rows=range(4), views=range(8), zoom=1):
    sea, lines = np.array((70, 100, 140)), []
    for r in rows:
        small = [np.kron(cell(ONE, r, v, PITCH, 1), np.ones((4, 4, 1), int)) for v in views]
        big = [done[r, v][0] for v in views]
        ys = np.where(np.hstack([filled(a) | filled(b) for a, b in zip(small, big)]).any(1))[0]
        crop = max(ys.min() - 4, 0), ys.max() + 5
        keep = [np.where((filled(a) | filled(b)).any(0))[0] for a, b in zip(small, big)]
        for cells in (small, big):
            lines.append(strip([c[:, max(k.min() - 4, 0):k.max() + 5] for c, k in zip(cells, keep)], sea, crop))
    save(lines, out, zoom)


if __name__ == "__main__":
    look = "--look" in sys.argv
    jobs = [(r, v) for r in range(4) for v in range(8)]
    if look:
        k = sys.argv.index("--look")
        jobs = [(int(sys.argv[k + 2]), int(c)) for c in sys.argv[k + 3]]
    with Pool(12) as pool:
        done = dict(zip(jobs, pool.map(draw, jobs, 1)))
    print("overlap with 1x:", {j: round(float(d[1]), 2) for j, d in done.items()})
    if look:
        board(done, sys.argv[k + 1], [jobs[0][0]], [v for _, v in jobs], 2)
        sys.exit()
    sheet = np.kron(ONE, np.ones((4, 4, 1), int))
    for (r, v), (img, _, _) in done.items():
        cell(sheet, r, v, PITCH, 4)[...] = img
    Image.fromarray(sheet.astype(np.uint8)).save(V / "256/water_32bpp.png")
    if "--board" in sys.argv:
        board(done, sys.argv[sys.argv.index("--board") + 1])
