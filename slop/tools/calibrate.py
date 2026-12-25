#!/usr/bin/env python3
"""Redraw first generation lorries from the 1x alone and set them next to upstream's 4x.

Usage: python slop/tools/calibrate.py OUTDIR
"""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "slop/tools"), str(ROOT / "slop/models")]
from spritekit import CELLS, render  # noqa: E402
import road_lorries as lorries  # noqa: E402

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
V = ROOT / "graphics/vehicles"
one = Image.open(V / "64/road_lorries_firstgeneration_32bpp.png").convert("RGB")
four = Image.open(V / "256/road_lorries_firstgeneration_32bpp.png").convert("RGB")


def background(a):
    return (a == [0, 0, 255]).all(2) | (a == [255, 255, 255]).all(2)


def score(ref1, img4):
    a, b = np.asarray(ref1).astype(int), np.asarray(img4).astype(int)
    h, w = a.shape[:2]
    m1, m4 = ~background(a), ~background(b)
    blocks = m4.reshape(h, 4, w, 4)
    cover = blocks.mean((1, 3)) >= .5
    mean = (b * m4[..., None]).reshape(h, 4, w, 4, 3).sum((1, 3)) / np.maximum(blocks.sum((1, 3)), 1)[..., None]
    both = m1 & cover
    return both.sum() / (m1 | cover).sum(), np.abs(a - mean)[both].mean()


KINDS = ("coal", "mail", "oil")


def job(args):
    row, view = args
    x, w, h = CELLS[view]
    ref = np.asarray(one.crop((x, 1 + row * 24, x + w, 1 + row * 24 + h)))
    return render(lorries.first(KINDS[row], view), view, seed=row + 1, guide=ref)[0]


if __name__ == "__main__":
    sheets = {k: Image.new("RGB", (174 * 4, 3 * 24 * 4), (0, 0, 255)) for k in ("one", "ours", "theirs")}
    jobs = [(row, view) for row in range(3) for view in range(8)]
    with Pool(12) as pool:
        images = pool.map(job, jobs, 1)
    total = []
    for (row, view), img in zip(jobs, images):
        x, w, h = CELLS[view]
        at = (x * 4, (1 + row * 24) * 4)
        ref = one.crop((x, 1 + row * 24, x + w, 1 + row * 24 + h))
        theirs = four.crop((x * 4, at[1], (x + w) * 4, at[1] + h * 4))
        sheets["ours"].paste(Image.fromarray(img), at)
        sheets["one"].paste(ref.resize((w * 4, h * 4), 0), at)
        sheets["theirs"].paste(theirs, at)
        total.append(score(ref, img) + score(ref, theirs))
        print(KINDS[row], view, "ours IoU %.3f diff %.1f | upstream IoU %.3f diff %.1f" % total[-1])
    print("mean", "ours IoU %.3f diff %.1f | upstream IoU %.3f diff %.1f" % tuple(np.mean(total, 0)))
    full = Image.new("RGB", (174 * 4, 9 * 24 * 4))
    for i, k in enumerate(("one", "ours", "theirs")):
        sheets[k].save(out / f"{k}.png")
        for r in range(3):
            full.paste(sheets[k].crop((0, r * 96, 696, r * 96 + 96)), (0, (r * 3 + i) * 96))
    full.resize((full.width * 2, full.height * 2), 0).save(out / "calibration.png")
