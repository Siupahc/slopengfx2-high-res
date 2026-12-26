#!/usr/bin/env python3
"""Finds areas of our buildings that are lighter or darker at 4x than at 1x: a missing opening, a wall in the wrong tone, a part left out.

Usage: compare_tones.py BUILD_DIR OUT.png [FROM]   shows 40 places from number FROM on, 1x above and 4x below, worst ones first.
BUILD_DIR is a checkout with generated images. Most places are harmless: roofs with other glints, edges that moved by a pixel.
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from skimage.filters import median
from skimage.measure import label, regionprops
from skimage.morphology import opening

ROOT = Path(__file__).resolve().parents[2]
BLUE = (0, 0, 255)


def ours():
    """The 4x building sheets that upstream does not have."""
    base = (ROOT / "slop/release/UPSTREAM").read_text().split()[0]
    new = subprocess.run(["git", "diff", "--name-only", "--diff-filter=A", base, "--", "graphics"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    return [Path(f) for f in new if "/256/" in f and f.endswith("_shape.png")]


def pair(build, path):
    name = path.name.removesuffix("_shape.png") + "_bt32bpp.png"
    files = [build / path.parent.parent / z / "pygen" / name for z in ("64", "256")]
    return [Image.open(f).convert("RGB") for f in files] if all(f.exists() for f in files) else None


def main():
    build, start = Path(sys.argv[1]), int(sys.argv[3]) if len(sys.argv) > 3 else 0
    hits = []
    for path in ours():
        images = pair(build, path)
        if not images:
            continue
        a, b = (np.asarray(i).astype(float) for i in images)
        h, w = min(a.shape[0], b.shape[0] // 4), min(a.shape[1], b.shape[1] // 4)
        a, b = a[:h, :w], b[:h * 4, :w * 4].reshape(h, 4, w, 4, 3).swapaxes(1, 2).reshape(h, w, 16, 3)
        solid = ~(b == BLUE).all(3).any(2) & ~(a == BLUE).all(2)
        off = median(np.where(solid, a.mean(2) - b.mean((2, 3)), 0), np.ones((5, 5)))
        for sign in (1, -1):
            for r in regionprops(label(opening((off * sign > 24) & solid, np.ones((3, 3))))):
                if r.area >= 14:
                    mean = off[tuple(r.coords.T)].mean()
                    hits.append((r.area * abs(mean), path.as_posix(), r.bbox, round(float(mean))))
    hits.sort(reverse=True)
    print(len(hits), "places")
    out = Image.new("RGB", (1600, 1640))
    pen = ImageDraw.Draw(out)
    for i, (_, path, box, mean) in enumerate(hits[start:start + 40]):
        print(i + start, path, box, mean)
        y, x, left, top = (box[0] + box[2]) // 2, (box[1] + box[3]) // 2, i % 8 * 200, i // 8 * 325
        for j, im in enumerate(pair(build, Path(path))):
            g = 1 + 3 * j
            out.paste(im.crop(((x - 24) * g, (y - 19) * g, (x + 24) * g, (y + 19) * g)).resize((192, 152), 0), (left, top + 14 + j * 154))
        pen.text((left + 2, top + 1), f"{i + start} {Path(path).stem[:18]} {mean}", fill="white")
    out.save(sys.argv[2])


if __name__ == "__main__":
    main()
