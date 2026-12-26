#!/usr/bin/env python3
"""The faces that Toyland's modern airport and hangar wear, at 4x: the *_toylandoverlaynormal.png that shapeproc.py lays over the buildings.

Usage: python slop/tools/make_faces.py      Places are pixels of the 1x sheet, read off upstream's own faces.
"""
from pathlib import Path

import numpy as np
from PIL import Image

FOLDER = Path(__file__).resolve().parents[2] / "graphics/stations/general"
BLACK, SOFT, WHITE = (0, 0, 0), (16, 16, 16), (255, 255, 255)


class Sheet:
    def __init__(self, name):
        self.name = name
        w, h = Image.open(FOLDER / f"64/{name}_toylandoverlaynormal.png").size
        self.a = np.zeros((h * 4, w * 4, 4), np.uint8)
        y, x = np.mgrid[:h * 4, :w * 4]
        self.x, self.y = (x + .5) / 4, (y + .5) / 4

    def fill(self, where, colour):
        self.a[where] = (*colour, 255)

    def line(self, points, colour=BLACK, width=.85):
        """A smooth stroke through the points."""
        p = np.array(points, float)
        for _ in range(3):  # corners cut off, ends kept
            p = np.concatenate([p[:1], np.stack([p[:-1] * .75 + p[1:] * .25, p[:-1] * .25 + p[1:] * .75], 1).reshape(-1, 2), p[-1:]])
        best = np.full(self.x.shape, 9.)
        for (xa, ya), (xb, yb) in zip(p, p[1:]):
            dx, dy = xb - xa, yb - ya
            t = np.clip(((self.x - xa) * dx + (self.y - ya) * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1)
            best = np.minimum(best, np.hypot(self.x - xa - t * dx, self.y - ya - t * dy))
        self.fill(best < width / 2, colour)

    def eye(self, x, y, rx, ry, slope, glint):
        """An oval on a slanting wall with a light spot."""
        u, v = self.x - x, self.y - y - slope * (self.x - x)
        self.fill((u / rx) ** 2 + (v / ry) ** 2 < 1, BLACK)
        u, v = self.x - glint[0], self.y - glint[1] - slope * (self.x - glint[0])
        self.fill(np.hypot(u, v) < .55, WHITE)

    def save(self):
        Image.fromarray(self.a).save(FOLDER / f"256/{self.name}_toylandoverlaynormal.png")


def both(points, middle):
    return points, [(2 * middle - x, y) for x, y in points]


s = Sheet("modernairport")
# Terminal: two eyes on the wall to the left.
s.eye(21.4, 62, 1.5, 1.75, .5, (20.9, 61))
s.eye(29.4, 66, 1.5, 1.75, .5, (28.9, 65))
# Tower: a face on the wall to the right.
s.eye(103, 62, 1.9, 1.8, -.5, (103.5, 61.2))
s.eye(111.1, 58, 1.9, 1.8, -.5, (111.6, 57.2))
s.line([(108.6, 67.6), (108.5, 66.5), (109.8, 66.4)])
s.line([(113.6, 69.4), (112.6, 71), (111, 72.9), (108.5, 74.5), (105.5, 74.2), (103.3, 72.7), (102, 71.8)])
s.line([(103.6, 70.4), (102.2, 71.6), (101.4, 73.4)])
# Rotunda: closed eyes and a wide grin.
for brow in both([(155.3, 65.6), (156.5, 64.3), (158.9, 63.4)], 163):
    s.line(brow, SOFT)
for lid in both([(156.4, 68.7), (157.6, 67.4), (159.4, 67.4), (160.6, 68.7)], 163):
    s.line(lid, SOFT)
t = np.abs(s.x - 163) / 10.6
upper, lower = 75.9 - 3.1 * t ** 2, 81.4 - 8.6 * t ** 2.4
mouth = (t < 1) & (s.y > upper) & (s.y < lower)
for there, tone in ((s.x < 160.5, 216), ((s.x >= 160.5) & (s.x < 165.5), 232), (s.x >= 165.5, 255)):
    s.fill(mouth & there, (tone,) * 3)
for x in (154.5, 157.4, 160.3, 163, 165.7, 168.6, 171.5):
    s.fill(mouth & (np.abs(s.x - x) < .3), SOFT)
for f in (lambda k: 75.9 - 3.1 * k ** 2, lambda k: 81.4 - 8.6 * k ** 2.4):
    s.line([(163 + 10.6 * k, f(abs(k))) for k in np.linspace(-1, 1, 41)], SOFT)
for corner in both([(152.6, 70.2), (152.2, 71.6), (152.4, 73)], 163):
    s.line(corner, SOFT)
for corner in both([(150.4, 72.7), (151.4, 71.8), (152.4, 71.6)], 163):
    s.line(corner, SOFT)
s.save()

s = Sheet("modernairdepots")
s.line([(10.4, 36.6), (11.5, 35.4), (13, 35.4), (14.4, 37.3), (16.6, 39.6)])
s.eye(12.9, 40.9, 1.9, 1.8, .4, (12.1, 40))
s.line([(19.3, 41.5), (21.2, 41.2), (23.5, 42.2), (25.6, 43.3), (26.5, 45.3)])
s.eye(20.9, 44.9, 1.9, 1.8, .4, (20.1, 44))
s.line([(6.5, 48.2), (6.5, 50.2), (8.5, 51.7), (12, 52.4), (17, 52.4), (20.2, 53.8), (22, 56.6), (24.2, 58.8), (28.6, 60.7)])
s.line([(5.3, 50.8), (6.5, 49.9)])
s.line([(28.6, 59), (28.6, 61.8)])
s.save()
