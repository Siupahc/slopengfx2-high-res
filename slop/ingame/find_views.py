#!/usr/bin/env python3
"""Finds each of the 8 views of a 4x vehicle row in screenshots and crops them, for a check on the road.

Usage: python slop/ingame/find_views.py SHEET_4X.png ROW SHOTS_DIR OUT.png [REFERENCE_SHOTS_DIR]
With a reference (same seed and count, other set), its crop of the same spot goes on top.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from spritekit import CELLS  # noqa: E402

sheet = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float)
row, shots, out = int(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
ref = Path(sys.argv[5]) if len(sys.argv) > 5 else None
AREA = (2400, 600, 5200, 1700)  # the yard, in the 5600x2400 picture
R = 100
found = {}
for path in sorted(shots.glob("shot*.png")):
    full = Image.open(path).convert("RGB")
    a = np.asarray(full.crop(AREA)).astype(float)
    fa, fa2 = np.fft.rfft2(a, axes=(0, 1)), np.fft.rfft2(a ** 2, axes=(0, 1))
    for v, (x, w, h) in enumerate(CELLS):
        if v in found:
            continue
        t = sheet[(1 + row * 24) * 4:(1 + row * 24 + h) * 4, x * 4:(x + w) * 4]
        m = ~(t == [0, 0, 255]).all(2)[..., None] * 1.0
        ft, fm = np.fft.rfft2(t * m, a.shape[:2], axes=(0, 1)), np.fft.rfft2(np.repeat(m, 3, 2), a.shape[:2], axes=(0, 1))
        err = np.fft.irfft2(fa2 * fm.conj() - 2 * fa * ft.conj(), a.shape[:2], axes=(0, 1)).sum(2) + (t ** 2 * m).sum()
        y, x0 = np.unravel_index(err.argmin(), err.shape)
        score = err.min() / m.sum() / 3
        if score < 60:  # nothing in front of it
            cx, cy = AREA[0] + x0 + w * 2, AREA[1] + y + h * 2
            found[v] = (path.name, cx, cy, score)
names = "N NE E SE S SW W NW".split()
rows = 2 if ref else 1
im = Image.new("RGB", (8 * (2 * R + 6), rows * (2 * R + 6)))
for v, (name, cx, cy, score) in sorted(found.items()):
    print(names[v], name, cx, cy, f"mean squared error {score:.1f}")
    for r, d in enumerate([ref, shots] if ref else [shots]):
        im.paste(Image.open(d / name).convert("RGB").crop((cx - R, cy - R, cx + R, cy + R)), (v * (2 * R + 6), r * (2 * R + 6)))
print("not seen unobstructed:", [names[v] for v in range(8) if v not in found])
im.save(out)
