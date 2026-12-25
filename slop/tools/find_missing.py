#!/usr/bin/env python3
"""Lists spots that a 1x building sheet has and our 4x sheet lacks: whole parts, flames, signs. Needs scipy.

Usage: python slop/tools/find_missing.py [SMALLEST]
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, find_objects, label

ROOT = Path(__file__).resolve().parents[2]
least = int(sys.argv[1]) if len(sys.argv) > 1 else 6


def full(path, kind):
    if not path.exists():
        return None
    a = np.asarray(Image.open(path).convert("RGBA")).astype(int)
    if kind == "shape":
        return (a[..., :3] != (0, 0, 255)).any(2) & (a[..., :3] != 255).any(2)
    return a[..., 3] > 0


ours = set(subprocess.run(["git", "diff", "--name-only", "--diff-filter=A", "main", "--", "graphics"], cwd=ROOT, capture_output=True, text=True).stdout.split())
for name in sorted(ours):
    if "/256/" not in name or not name.endswith("_shape.png"):
        continue
    for kind in ("shape", "overlaynormal"):
        big, small = (ROOT / (name.replace("/256/", f"/{z}/")[:-9] + kind + ".png") for z in (256, 64))
        a, b = full(small, kind), full(big, kind)
        if a is None:
            continue
        if b is None:
            b = np.zeros((a.shape[0] * 4, a.shape[1] * 4), bool)
        b = b[:a.shape[0] * 4, :a.shape[1] * 4].reshape(a.shape[0], 4, a.shape[1], 4).any((1, 3))
        spots, _ = label(a & ~binary_dilation(b, iterations=1), np.ones((3, 3)))
        for k, box in enumerate(find_objects(spots), 1):
            n = (spots[box] == k).sum()
            if n >= least:
                print(f"{name[9:-10]:55} {kind:14} {n:4} pixels at {box[1].start},{box[0].start} to {box[1].stop},{box[0].stop}")
