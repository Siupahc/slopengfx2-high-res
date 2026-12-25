#!/usr/bin/env python3
"""The engines that upstream has not drawn at 4x: temperate, arctic and tropical rail, monorail and maglev.

Usage: python slop/tools/make_trains.py                      writes the sheets in graphics/vehicles/256
       python slop/tools/make_trains.py --board OUT.png      also draws 1x and 4x of everything, labelled
Upstream's own 4x sheet rail_engines_temperate stays as it is, so our rail engines go to rail_engines_temperate_slop.
"""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "slop/tools"), str(ROOT / "slop/models")]
from PIL import ImageDraw, ImageFont  # noqa: E402
import engines  # noqa: E402
import overseas  # noqa: E402
import steam  # noqa: E402
import upstream  # noqa: E402
from pixelkit import BLANK, CELLS  # noqa: E402

V = ROOT / "graphics/vehicles"
SHEETS = {"rail": ("rail_engines_temperate", "rail_engines_temperate_slop"), "mono": ("monorail_engines",) * 2, "maglev": ("maglev_engines",) * 2,
          "arctic": ("rail_engines_arctictropic",) * 2, "tropic": ("rail_engines_tropical",) * 2}
MODELS = {**engines.ENGINES, **steam.STEAM, **overseas.OVERSEAS}
FOUR_VIEWS = {("rail", 3), ("rail", 4), ("rail", 5), ("mono", 0), ("maglev", 0), ("maglev", 1),
              ("arctic", 4), ("arctic", 6), ("tropic", 4), ("tropic", 6)}  # same at both ends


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


NAMES = {("rail", 0): "Jubilee", ("rail", 1): "A4", ("rail", 2): "Tank engine", ("rail", 3): "Hendry 25", ("rail", 4): "UU 37",
         ("rail", 5): "SH 30 / 40", ("rail", 7): "Manley-Morel", ("rail", 9): "Asia Star", ("rail", 10): "T.I.M.",
         ("mono", 0): "X2001", ("mono", 1): "Millennium Z1", ("maglev", 0): "Lev1 Leviathan", ("maglev", 1): "Lev2 Cyclops",
         ("maglev", 2): "Lev3 Pegasus", ("maglev", 3): "Lev4 Chimaera",
         **{(k, r): n for r, n in enumerate(("CS 2400", "Centennial", "CS 4000", "Wills 2-8-0", "Kelling 3100", "Turner Turbo", "MJS 1000", "MJS 250"))
            for k in ("arctic", "tropic")}}
WHO = {"1x": ((60, 60, 60), "1x, original"), "up": ((150, 95, 0), "4x, Zephyris"), "ours": ((20, 90, 160), "4x, ours")}


def board(done, out, kinds, zoom=3):
    """Always 8 views a row, one kind of picture a row, with a coloured label that says whose it is."""
    rows = [("SH 125", "up", [upstream.cell(upstream.SH125, v) for v in range(8)], []),
            ("Dash", "up", [upstream.cell(upstream.DASH, v) for v in range(8)], [])]
    for key in sorted((k for k in MODELS if k[0] in kinds), key=lambda k: (list(SHEETS).index(k[0]), k[1])):
        kind, row = key
        of = [v % 4 if key in FOUR_VIEWS else v for v in range(8)]
        rows += [(NAMES[key], "1x", [np.kron(cell(one(kind), row, v, 1), np.ones((4, 4, 1), int)) for v in of], []),
                 (NAMES[key], "ours", [done[kind, row, v] for v in of], [2, 6] if key == ("rail", upstream.A4) else [])]
    left, h = 190, 94 * zoom
    strips = [strip(r[2]) for r in rows]
    img = Image.new("RGB", (left * zoom // 2 + strips[0].shape[1] * zoom, h * len(rows)), (90, 140, 70))
    pen = ImageDraw.Draw(img)
    big, small = ImageFont.load_default(30), ImageFont.load_default(26)
    for n, (name, who, cells, theirs) in enumerate(rows):
        a = np.where((strips[n] == BLANK).all(2)[..., None], (90, 140, 70), strips[n])
        x0 = left * zoom // 2
        img.paste(Image.fromarray(np.kron(a, np.ones((zoom, zoom, 1))).astype(np.uint8)), (x0, n * h))
        colour, text = WHO[who]
        pen.rectangle((0, n * h + 4, x0 - 12, (n + 1) * h - 5), fill=colour)
        pen.text((14, n * h + 90), name, fill="white", font=big)
        pen.text((14, n * h + 135), text, fill="white", font=small)
        at = x0
        for v, c in enumerate(cells):
            wide = (c.shape[1] + 6) * zoom
            if v in theirs:
                pen.rectangle((at, n * h + 6, at + wide - 4, (n + 1) * h - 6), outline=(255, 170, 0), width=4)
                pen.text((at + 10, n * h + 10), "Zephyris", fill="white", font=small)
            at += wide
    img.save(out)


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
        out = Path(sys.argv[sys.argv.index("--board") + 1])
        board(done, out, ("rail", "mono", "maglev"))
        board(done, out.with_stem(out.stem + "-overseas"), ("arctic", "tropic"))
