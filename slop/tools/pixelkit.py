#!/usr/bin/env python3
"""Second painter, for vehicles with flat sides and crisp drawing: trains, ships, aircraft.

spritekit shades surfaces and rounds the result. Upstream's own 4x trains are not made like that: every pixel is
placed. So here a shape is cast with exactly one ray per pixel, and paint code then works on whole pixels:
flat tones per side, bands along the roof, lines that are one pixel wide in every view, windows from one pattern.
Nothing is blended, nothing is random, and the 1x sprite is not used as a guide.

Units are 1x pixels of the side view: x forward from the tail, y to the vehicle's right, z up from the rail.
"""
import numpy as np
import spritekit as kit
from spritekit import CELLS, HEADING

BLANK = np.array((0, 0, 255))
CC, GLASS = kit.RAMPS["cc"], kit.RAMPS["glass"]
GREY = kit.RAMPS["grey"]
YELLOW = [(68, 24, 0), (96, 44, 4), (128, 68, 8), (156, 96, 16), (184, 120, 24), (204, 136, 8), (212, 156, 32), (232, 184, 16),
          (252, 208, 0), (252, 232, 60), (252, 252, 128)]
RED = [(64, 0, 4), (88, 4, 16), (112, 16, 32), (136, 32, 52), (160, 56, 76)]
OLIVE = [(32, 24, 0), (48, 44, 4), (64, 60, 12), (80, 76, 20)]  # ship decks
BOAT = [(92, 0, 0), (128, 0, 0), (160, 0, 0), (196, 0, 0), (224, 0, 0), (252, 0, 0), (252, 52, 52)]
CRANE = [(96, 44, 4), (128, 68, 8), (156, 96, 16), (204, 136, 8), (252, 136, 0), (252, 156, 0)]
STEEL = [(52, 60, 72), (68, 76, 92), (88, 96, 112), (108, 116, 132), (132, 140, 152), (156, 160, 172), (176, 184, 196), (204, 208, 220)]
SAND = [(104, 80, 44), (124, 104, 72), (152, 132, 92), (184, 160, 120), (212, 188, 148), (244, 220, 176)]
RAMPS = {"cc": CC, "glass": GLASS, "grey": GREY, "yellow": YELLOW, "red": RED, "olive": OLIVE, "boat": BOAT, "crane": CRANE, "steel": STEEL, "sand": SAND}
IDS = list(RAMPS)
TABLE = np.zeros((len(IDS), 16, 3), int)
for _k, _n in enumerate(IDS):
    TABLE[_k] = [RAMPS[_n][min(i, len(RAMPS[_n]) - 1)] for i in range(16)]


def projection(view, length=27.0, height=1.0):
    """Measured on upstream's 4x Dash and coaches: the diagonal views run exactly along 2:1 pixel lines."""
    s = 14 / 27 * 27 / length  # a longer vehicle is squeezed into the same cell
    e = 27 / length
    m = {
        0: [[0, 1, 0, 4], [-13 / length, 0, -1, 16 + 7.75]],
        1: [[s, .75, 0, 4], [-s / 2, .375, -.8, 13 - 1.5 + .8 * 7.75]],
        2: [[e, 0, 0, 2], [0, .53, -1, 15 - 4 * .53]],
        3: [[s, -.75, 0, 4], [s / 2, .375, -.8, 6.25 - 1.5 + .8 * 7.75]],
        4: [[0, -1, 0, 4], [13 / length, 0, -1, 3 + 7.75]],
    }
    if view <= 4:
        a = np.array(m[view], float)
    else:
        a = np.array(m[8 - view], float)
        a[0] *= -1
        a[0, 3] += CELLS[view][1]
        a[:, 1] *= -1
    a[1, 2] *= height
    return a


def dimetric(view, size, centre=(0, 0, 0), at=None, rise=.87):
    """The projection of ships and aircraft: a true 2:1 view, x and y half as high as wide on screen."""
    (fe, fs), (re, rs) = HEADING[view]
    a = np.array([[fe, re, 0, 0], [fs / 2, rs / 2, -rise, 0]], float)
    at = (size[0] / 2, size[1] / 2) if at is None else at
    a[:, 3] = np.array(at) - a[:, :3] @ np.array(centre, float)
    return a


def cast(parts, view, matrix, zoom=4, size=None):
    """One ray through the middle of every pixel. Returns position, normal and part number, or nan and -1."""
    w1, h1 = size or CELLS[view][1:]
    w, h = w1 * zoom, h1 * zoom
    a = matrix[:, :3]
    d = np.cross(a[0], a[1])
    d /= np.linalg.norm(d)
    if d[2] > 0 or (abs(d[2]) < 1e-9 and d[1] > 0):
        d = -d
    ys, xs = np.mgrid[0:h, 0:w]
    s = np.column_stack([(xs.ravel() + .5) / zoom, (ys.ravel() + .5) / zoom]) - matrix[:, 3]
    p = s @ np.linalg.pinv(a).T
    far = 34 if size is None else 70
    p += d * (((np.array([14 if size is None else 0, 0, 5.0]) - p) @ d) - far)[:, None]
    t, alive, hit = np.zeros(len(p)), np.arange(len(p)), np.zeros(len(p), bool)

    def field(q):
        return np.min([f(q) for f in parts], axis=0)
    for _ in range(140 if size is None else 260):
        q = p[alive] + d * t[alive, None]
        dist = field(q)
        done = dist < .008
        hit[alive[done]] = True
        t[alive] += np.where(done, 0, np.maximum(dist * .9, .006))
        alive = alive[~done & (t[alive] < 2 * far + 4)]
        if not len(alive):
            break
    q = p + d * t[:, None]
    q[~hit] = np.nan
    n = np.full_like(q, np.nan)
    who = np.full(len(q), -1)
    i = np.where(hit)[0]
    if len(i):
        e = .05
        g = np.column_stack([field(q[i] + np.eye(3)[k] * e) - field(q[i] - np.eye(3)[k] * e) for k in range(3)])
        n[i] = g / np.maximum(np.linalg.norm(g, axis=1), 1e-9)[:, None]
        who[i] = np.argmin([f(q[i]) for f in parts], axis=0)
    return q.reshape(h, w, 3), n.reshape(h, w, 3), who.reshape(h, w)


def between(a, lo, hi):
    return (a >= lo) & (a < hi)


class Pen:
    """The canvas of one view. Masks are boolean images; values are steps on a ramp of RAMPS."""

    def __init__(self, parts, view, length=27.0, matrix=None, size=None):
        self.view, self.length = view, length
        self.matrix = projection(view, length) if matrix is None else matrix
        q, n, self.who = cast(parts, view, self.matrix, size=size)
        self.x, self.y, self.z = np.moveaxis(np.nan_to_num(q, nan=-99), 2, 0)
        self.nx, self.ny, self.nz = np.moveaxis(np.nan_to_num(n), 2, 0)
        self.on = self.who >= 0
        self.h, self.w = self.on.shape
        self.py, self.px = np.mgrid[0:self.h, 0:self.w]
        self.kind, self.val = np.full(self.on.shape, -1), np.zeros(self.on.shape)
        (fe, fs), (re, rs) = HEADING[view]
        self.east = self.nx * fe + self.ny * re
        self.south = self.nx * fs + self.ny * rs
        # The flank we look at: +1 the vehicle's right side, -1 its left, 0 none.
        self.flank = 1 if view in (1, 2, 3) else -1 if view in (5, 6, 7) else 0
        self.lit = "light" if view in (1, 5) else "dark" if view in (3, 7) else "mid"
        self.end = 1 if view in (3, 4, 5) else -1 if view in (0, 1, 7) else 0  # which end wall shows
        self.s = self.y if view in (0, 1, 2, 7) else -self.y  # across, growing towards the light
        self.right = -self.y if view in (3, 4, 5) else self.y  # across the visible end, to the right of the screen

    # --- fills ---
    def put(self, where, ramp, value):
        where = where & self.on
        self.kind[where] = IDS.index(ramp)
        self.val[where] = np.broadcast_to(value, where.shape)[where]

    def add(self, where, delta):
        self.val[where] += np.broadcast_to(delta, where.shape)[where]

    def shade(self, where, ramp, base, east=2.0, up=1.0, south=0.0):
        """Rounded surfaces: tone from the direction the surface faces, in flat steps."""
        self.put(where, ramp, np.rint(base + east * self.east + up * self.nz + south * self.south))

    def side_tone(self, ramp):
        return {"cc": {"light": 4, "mid": 3, "dark": 1}, "yellow": {"light": 7.5, "mid": 5, "dark": 4},
                "grey": {"light": 2, "mid": 1, "dark": 0}, "glass": {"light": 0, "mid": 0, "dark": 0}}[ramp][self.lit]

    # --- lines, always one pixel wide ---
    def _edge(self, c, at, where, axis):
        above = c >= at
        nxt = np.roll(above, -1, axis)
        ok = where & np.roll(where, -1, axis)
        return ok & (above != nxt)

    def upright(self, c, at, where):
        """Pixels just left of the place where c passes a value."""
        return self._edge(c, at, where & self.on, 1)

    def level(self, c, at, where):
        """Pixels just above the place where c passes a value."""
        return self._edge(c, at, where & self.on, 0)

    def seam(self, at, where):
        """A line across the vehicle at x = at, on a surface that faces up."""
        return self.upright(self.x, at, where) if self.view in (2, 6) else self.level(self.x, at, where)

    def border(self, where, sides="lrtb"):
        """The outermost pixels of a region."""
        p = np.pad(where, 1)
        out = np.zeros_like(where)
        for k, q in (("l", p[1:-1, :-2]), ("r", p[1:-1, 2:]), ("t", p[:-2, 1:-1]), ("b", p[2:, 1:-1])):
            if k in sides:
                out |= where & ~q
        return out

    def count(self, where):
        """Column number from the left, and row number from the top of each column, within a region."""
        cols = np.cumsum(where.any(0)) - 1
        rows = np.cumsum(where, 0) - 1
        i = np.where(where, cols[None, :], 0)
        return i, np.where(where, rows, 0)

    # --- upstream's windows ---
    def pane(self, where, shift=0, rim=True, dash=True):
        """Glass after upstream's Dash: dark at the top left, lighter below a staircase, dashed reflections,
        a light line on the right and along the sill."""
        if not where.any():
            return
        i, j = self.count(where)
        w, h = i.max() + 1, j.max() + 1
        k = 2 if self.view % 2 else 1  # diagonal views show half the width
        t = (i + .5) * k * .55 + (j + .5) * (13 / max(h, 9)) * 1.1
        lim = 7.5 + shift
        v = np.where(t < lim, 0, np.where(t < lim + 1.6, 1, 2))
        if dash and w > (9 if k == 2 else 18):  # a wide windscreen: a few long strokes, not a carpet of dots
            diag = i + (j if k == 1 else -j) + 40 + shift
            n = 11 if k == 2 else 13
            v = np.where(((diag % n == 0) | (diag % n == 2)) & (j % 7 < 4), np.where(v == 0, 3, 4), v)
        elif dash:
            diag = (i * k - j * (1 if k == 1 else 2) + 20 + shift)
            v = np.where((diag % 7 < k) & (j % 5 != 4) & (j % 5 != 1), np.where(v == 0, 3, 4), v)
        self.put(where, "glass", v)
        if rim and w > (3 if k == 2 else 6) and h > 3:
            self.put(where & (i == w - 1), "glass", np.where(j < 2, 5, 6))
            self.put(where & self.border(where, "b"), "glass", 6)
            self.put(where & (i == 0) & self.border(where, "b"), "glass", 5)

    # --- lines in space, for pantographs, rods and rails ---
    def project(self, p):
        p = np.asarray(p, float)
        return (self.matrix[:, :3] @ p + self.matrix[:, 3]) * 4

    def wire(self, pts, ramp, value, thick=1, only=None, shift=0):
        """A polyline through points in space, drawn pixel by pixel over everything. shift: pixels to the right."""
        for a, b in zip(pts[:-1], pts[1:]):
            (x0, y0), (x1, y1) = np.floor(self.project(a)), np.floor(self.project(b))
            n = int(max(abs(x1 - x0), abs(y1 - y0), 1))
            for k in range(n + 1):
                x, y = int(round(x0 + (x1 - x0) * k / n)) + shift, int(round(y0 + (y1 - y0) * k / n))
                for dy in range(thick):
                    if 0 <= y + dy < self.h and 0 <= x < self.w and (only is None or only[y + dy, x]):
                        self.on[y + dy, x] = True
                        self.kind[y + dy, x], self.val[y + dy, x] = IDS.index(ramp), value

    def image(self):
        out = np.empty((self.h, self.w, 3), int)
        out[:] = BLANK
        ok = self.on & (self.kind >= 0)
        size = np.array([len(RAMPS[k]) for k in IDS])
        v = np.clip(np.rint(self.val[ok]).astype(int), 0, size[self.kind[ok]] - 1)
        out[ok] = TABLE[self.kind[ok], v]
        return out
