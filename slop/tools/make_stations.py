#!/usr/bin/env python3
"""Writes the 4x sources of what belongs to transport and is missing upstream: depots, docks and locks, the rail waypoint.

--look OUT.png [--zoom N] draws boards (1x left, ours right) and writes no sheet. Names pick sheets, NAME:ROW,ROW single cells.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "slop/tools"), str(ROOT / "slop/models")]
import depots  # noqa: E402
import shapekit  # noqa: E402
from make_houses import enlarge_shading, score  # noqa: E402

SMALL, BIG = ROOT / "graphics/stations/general/64", ROOT / "graphics/stations/general/256"
TONES = {a: b for m in map(shapekit.MATS.get, ("main", "alt", "roof", "glass", "wood", "metal")) for a, b in ((m[0], m[1]), (m[1], m[0]))}


def finish(c, flip):
    """What a drawing leaves behind: palette numbers, painted colours, light and shade, regions."""
    code, over, tint, marks = c.code.copy(), c.over.copy(), c.tint.copy(), c.marks.copy()
    for k, rgb in depots.PAINT.items():
        over[code == k] = (*rgb, 255)
        code[code == k] = shapekit.MATS["main"][1]
    if flip:
        code = np.vectorize(lambda v: TONES.get(v, v))(code[:, ::-1])
        over, tint, marks = over[:, ::-1], tint[:, ::-1], marks[:, ::-1]
    return code, over, tint, np.where(code > 0, marks, 0)


class Done:
    def __init__(self, c, flip):
        self.code, self.over, self.tint, self.marks = finish(c, flip)
        self.h, self.w = self.code.shape

    def result(self):
        return self.code


def cells(name):
    if name in depots.SHEETS:
        build, swap = depots.SHEETS[name]
        front, back = build(True)(), build(False)()
        return {(1, 1 + 65 * k): Done(c, flip) for k, (c, flip) in enumerate(((front, 0), (front, 1), (back, 0), (back, 1)))}, swap
    if name == "railwaypoint":
        return {k: Done(*v) for k, v in depots.waypoint(name).items()}, False
    import waterside
    return {k: Done(*v) for k, v in waterside.cells(name).items()}, True


def write(name, part, swap):
    source, target = SMALL / f"{name}_shape.png", BIG / f"{name}_shape.png"
    sheet = shapekit.sheet(source, part, swap)
    sheet.save(target)
    w, h = sheet.size
    over, shade = np.zeros((h, w, 4), np.uint8), np.zeros((h, w, 4), np.uint8)
    old = SMALL / f"{name}_overlayshading.png"
    if old.exists() and not name.startswith("docks"):  # there the drawing holds all of it
        a = np.asarray(Image.open(old).convert("RGBA"))
        out, _ = enlarge_shading(a, np.zeros(a.shape[:2], bool))
        shade[:out.shape[0], :out.shape[1]] = out[:h, :w]
    mask = SMALL / f"{name}_regionmask.png"
    if mask.exists():
        region = Image.open(mask)
        table, region = region.getpalette(), np.kron(np.asarray(region), np.ones((4, 4), np.uint8))[:h, :w].copy()
    for (x, y), c in part.items():
        box = np.s_[y * 4:y * 4 + c.h, x * 4:x * 4 + c.w]
        over[box] = c.over
        on = c.tint >= 0
        shade[box][on] = np.stack([c.tint[on]] * 3 + [np.full(on.sum(), 255)], 1)
        if mask.exists():
            r = region[box]
            r[(r == 2) & (c.marks != 2)] = 1
            r[c.marks == 2] = 2
    if (over[..., 3] > 0).any():
        Image.fromarray(over).save(BIG / f"{name}_overlaynormal.png")
    if (shade[..., 3] > 0).any():
        Image.fromarray(shade).save(BIG / f"{name}_overlayshading.png")
    if mask.exists():
        out = Image.fromarray(region, "P")
        out.putpalette(table)
        out.save(BIG / f"{name}_regionmask.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("sheets", nargs="*")
    parser.add_argument("--look")
    parser.add_argument("--zoom", type=int, default=1)
    args = parser.parse_args()
    boards = []
    for name in args.sheets or [*depots.SHEETS, "railwaypoint", "docksandlocks", "docksandlocks_sealevel"]:
        name, _, only = name.partition(":")
        part, swap = cells(name)
        small = np.asarray(Image.open(SMALL / f"{name}_shape.png").convert("RGB"))
        for k, ((x, y), c) in enumerate(part.items()):
            if only and str(k) not in only.split(","):
                continue
            piece, big = small[y:y + c.h // 4, x:x + c.w // 4], shapekit.rgb(c.code)
            iou, diff = score(piece, big)
            print(f"{name} {k}: overlap {iou:.3f}, colour {diff:.1f}")
            big = np.where(c.over[..., 3:] > 0, c.over[..., :3], big)
            boards.append(np.concatenate([np.kron(piece, np.ones((4, 4, 1), np.uint8)), big], 1))
        if not args.look:
            write(name, part, swap)
    if args.look:
        wide, high = max(b.shape[1] for b in boards) + 6, max(b.shape[0] for b in boards) + 6
        cols = min(max(1, 1600 // (wide * args.zoom)), len(boards))
        out = Image.new("RGB", (cols * wide, -(-len(boards) // cols) * high), "white")
        for i, b in enumerate(boards):
            out.paste(Image.fromarray(b), (i % cols * wide, i // cols * high))
        out.resize((out.width * args.zoom, out.height * args.zoom), 0).save(args.look)


if __name__ == "__main__":
    main()
