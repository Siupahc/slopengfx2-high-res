#!/usr/bin/env python3
"""Compare a 4x sprite sheet, shrunk, with its 1x sheet.

Usage: python3 slop/tools/compare_zoom.py SHEET_1X.png SHEET_4X.png [X Y W H]
X Y W H limits it to a part of the sheet, in 1x pixels (a row of 8 views: 0 ROW*24 175 24).
Prints the silhouette overlap (IoU, 1.0 is identical) and the mean RGB difference on shared
pixels. Transparent blue and white count as background, so white details are ignored.
Whole-sheet numbers only: a good score does not replace looking at the sprites.
"""
import sys
import numpy as np
from PIL import Image


def load(path):
    rgb = np.asarray(Image.open(path).convert("RGB")).astype(int)
    background = (rgb == [0, 0, 255]).all(2) | (rgb == [255, 255, 255]).all(2)
    return rgb, ~background


one, mask1 = load(sys.argv[1])
four, mask4 = load(sys.argv[2])
if len(sys.argv) > 3:
    x, y, w, h = map(int, sys.argv[3:7])
    one, mask1 = one[y:y + h, x:x + w], mask1[y:y + h, x:x + w]
    four, mask4 = four[y * 4:(y + h) * 4, x * 4:(x + w) * 4], mask4[y * 4:(y + h) * 4, x * 4:(x + w) * 4]
h = min(mask1.shape[0], mask4.shape[0] // 4)
w = min(mask1.shape[1], mask4.shape[1] // 4)
one, mask1 = one[:h, :w], mask1[:h, :w]
four, mask4 = four[:h * 4, :w * 4], mask4[:h * 4, :w * 4]
blocks = mask4.reshape(h, 4, w, 4)
covered = blocks.mean((1, 3)) >= 0.5
colour = (four * mask4[..., None]).reshape(h, 4, w, 4, 3).sum((1, 3)) / np.maximum(blocks.sum((1, 3)), 1)[..., None]
shared = covered & mask1
print(f"silhouette IoU {shared.sum() / (covered | mask1).sum():.3f}   "
      f"mean RGB difference {np.abs(one - colour)[shared].mean():.1f}")
