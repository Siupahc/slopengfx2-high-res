#!/usr/bin/env python3
"""All aircraft at 4x, drawn from scratch: upstream has none.

Usage: python slop/tools/make_aircraft.py [--board OUT_PREFIX]
       python slop/tools/make_aircraft.py --look OUT.png SHEET ROWS VIEWS    draws only those (SHEET 0 real, 1 future)
"""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "slop/tools"), str(ROOT / "slop/models")]
from cellboard import cell, filled, place, save, strip  # noqa: E402
import aircraft  # noqa: E402

V = ROOT / "graphics/vehicles"
PITCH = 81
NAMES = ["air_real", "air_futuristic"]
MODELS = [aircraft.REAL, aircraft.FUTURE]
ONE = [np.asarray(Image.open(V / f"64/{n}_32bpp.png").convert("RGB")).astype(int) for n in NAMES]


def draw(job):
    s, row, view = job
    return place(MODELS[s][row](view).image(), cell(ONE[s], row, view, PITCH, 1))


def board(done, out, s, rows, views, zoom=1):
    grass, lines = np.array((92, 132, 72)), []
    for r in rows:
        small = [np.kron(cell(ONE[s], r, v, PITCH, 1), np.ones((4, 4, 1), int)) for v in views]
        big = [done[s, r, v][0] for v in views]
        ys = np.where(np.hstack([filled(a) | filled(b) for a, b in zip(small, big)]).any(1))[0]
        crop = max(ys.min() - 4, 0), ys.max() + 5
        keep = [np.where((filled(a) | filled(b)).any(0))[0] for a, b in zip(small, big)]
        for cells in (small, big):
            lines.append(strip([c[:, max(k.min() - 4, 0):k.max() + 5] for c, k in zip(cells, keep)], grass, crop))
    save(lines, out, zoom)


if __name__ == "__main__":
    look = "--look" in sys.argv
    jobs = [(s, r, v) for s in (0, 1) for r in range(len(MODELS[s])) for v in range(8)]
    if look:
        k = sys.argv.index("--look")
        sheet, rows, views = int(sys.argv[k + 2]), [int(c) for c in sys.argv[k + 3].split(",")], [int(c) for c in sys.argv[k + 4]]
        jobs = [(sheet, r, v) for r in rows for v in views]
    with Pool(20) as pool:
        done = dict(zip(jobs, pool.map(draw, jobs, 1)))
    for s, r in sorted({j[:2] for j in jobs}):
        print(NAMES[s], r, MODELS[s][r].__name__, [round(float(d[1]), 2) for j, d in done.items() if j[:2] == (s, r)])
    if look:
        board(done, sys.argv[k + 1], sheet, rows, views, 2)
        sys.exit()
    for s, name in enumerate(NAMES):
        out = np.kron(ONE[s], np.ones((4, 4, 1), int))
        for (t, r, v), (img, _, _) in done.items():
            if t == s:
                cell(out, r, v, PITCH, 4)[...] = img
        Image.fromarray(out.astype(np.uint8)).save(V / f"256/{name}_32bpp.png")
        if "--board" in sys.argv:
            board(done, sys.argv[sys.argv.index("--board") + 1] + f"-{name[4:]}.png", s, range(len(MODELS[s])), range(8))
    name = "vehicles_air_rotoreffect_32bpp.png"
    out = np.kron(np.asarray(Image.open(V / "64" / name).convert("RGB")), np.ones((4, 4, 1), np.uint8))
    for k in range(4):
        cell(out, 0, k, PITCH, 4)[...] = aircraft.rotor(k)
    Image.fromarray(out).save(V / "256" / name)
