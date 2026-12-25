#!/usr/bin/env python3
"""The disaster vehicles at 4x, drawn from scratch: upstream has none.

Usage: python slop/tools/make_disasters.py [--look OUT.png CELL,CELL... [ZOOM]]     cells 0-15, or a0-a2 for the airship
--look draws only those, next to the 1x, and writes no sheet.
"""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "slop/tools"), str(ROOT / "slop/models")]
from cellboard import filled, place, save, strip  # noqa: E402
import disasters as d  # noqa: E402

V = ROOT / "graphics/vehicles"
ONE = {n: np.asarray(Image.open(V / f"64/disaster_{n}_32bpp.png").convert("RGB")).astype(int) for n in ("airship", "other")}
SIDE = {"airship": 80, "other": 48}


def cell(sheet, name, k, z):
    s = SIDE[name]
    return sheet[z:(s + 1) * z, (1 + k * (s + 1)) * z:(k + 1) * (s + 1) * z]


def draw(job):
    name, k = job
    small = cell(ONE[name], name, k, 1)
    if name == "airship" and k == 2:
        return d.wreck(small)
    img = (d.AIRSHIP if name == "airship" else d.OTHER)[k]()
    if name == "airship" or k != 12:
        img, score, at = place(img, small, 32)
        print(name, k, "overlap %.2f" % score, at, flush=True)
    if name == "other":
        if k < 2:  # the rim has to meet the lamps
            img = np.roll(img, -3, 0)
        if k in (0, 12):
            img = d.lamps(img, small)
        if k == 11:
            d.flame(img, (14.8, 22.7), (19.2, 21.3), 2.8, ((20, 20.6, 3), (22.4, 19.4, 2.4), (23.6, 18.4, 2)))
            d.flame(img, (36, 32), (40.4, 30.4), 2.8, ((41.6, 29.4, 3), (43.2, 28.2, 2.4), (45, 27, 2)))
        if k == 15:
            d.flame(img, (24.2, 28.2), (20, 30.8), 3.2)
    return img


if __name__ == "__main__":
    jobs = [("airship", k) for k in range(3)] + [("other", k) for k in range(16)]
    look = "--look" in sys.argv
    if look:
        at = sys.argv.index("--look")
        jobs = [("airship", int(c[1:])) if c[0] == "a" else ("other", int(c)) for c in sys.argv[at + 2].split(",")]
    with Pool(12) as pool:
        done = dict(zip(jobs, pool.map(draw, jobs, 1)))
    if look:
        rows = []
        for name in SIDE:
            mine = [j for j in jobs if j[0] == name]
            if mine:
                small = [np.kron(cell(ONE[name], *j, 1), np.ones((4, 4, 1), int)) for j in mine]
                ys = np.where(np.hstack([filled(a) for a in small]).any(1))[0]
                crop = max(ys.min() - 6, 0), ys.max() + 7
                rows += [strip(c, np.array((92, 132, 72)), crop) for c in (small, [done[j] for j in mine])]
        save(rows, sys.argv[at + 1], int(sys.argv[at + 3]) if len(sys.argv) > at + 3 else 2)
        sys.exit()
    for name in SIDE:
        sheet = np.kron(ONE[name], np.ones((4, 4, 1), int))
        for (n, k), img in done.items():
            if n == name:
                cell(sheet, name, k, 4)[...] = img
        Image.fromarray(sheet.astype(np.uint8)).save(V / f"256/disaster_{name}_32bpp.png")
