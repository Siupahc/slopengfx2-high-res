"""Enlarges the ground below buildings (`*_base_shape.png`).

Lots are flat areas with straight borders along the two axes of the map. So a 4x pixel looks at the 1x pixels round its own
spot *on the ground*: borders come out as clean 2:1 lines. Whatever stands on the ground is taken away first and drawn anew:
pickets and greenery here, the rest by hand in `slop/models/yards.py`.
"""
import numpy as np
from PIL import Image

from housekit import House
from shapekit import MATS, RGB, L, R, T

NAMES = {(0, 0, 0): 1, (16, 16, 16): 1, (32, 80, 4): 82, (88, 52, 12): 107, (132, 132, 132): 8, (48, 48, 48): 3, (0, 0, 255): 0,
         (108, 44, 28): 108, **{RGB[k]: k for k in (41, 42, 43, 90, 91, 92, 108, 109, 110)}}
GROUND = (82, 107, 8, 3, 1)
GREEN = MATS["hedge"]
NONE = 255  # no ground at all, where a sheet leaves out a part of its lot


def codes(rgb):
    out = np.full(rgb.shape[:2], 0)
    for colour, k in NAMES.items():
        out[(rgb == colour).all(2)] = k
    return out


def spread(code, holes, inside=None):
    """Fills `holes` with the nearest other value, going outwards step by step."""
    code, holes = code.copy(), holes.copy()
    while holes.any():
        before = holes.copy()
        for dy, dx in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            near, bad = np.roll(code, (dy, dx), (0, 1)), np.roll(before, (dy, dx), (0, 1))
            ok = holes & ~bad & (near != 0)
            code[ok], holes[ok] = near[ok], False
        if (before == holes).all():
            break
    return code


def lot(w, h, corner, deep, wide):
    """The tile outline at 1x: `deep` pixels of p, `wide` pixels of q from the front corner."""
    x, y = np.meshgrid(np.arange(w), np.arange(h))
    return outline(x, y, corner[0], h, deep, wide, 1)


def outline(x, y, fx, bottom, deep, wide, zoom):
    """Upstream's lot shape: rows are 4 pixels wide at the very top and bottom and grow by 4."""
    u, k = x + .5 - fx * zoom, bottom - 1 - y  # k: rows from the bottom
    n = (deep + wide) // 2 * zoom - 1  # rows of the whole lot
    left = np.minimum(2 + 2 * k, 2 * (n - 1 - k) + 2 + (deep - wide) * zoom)
    right = np.minimum(2 + 2 * k, 2 * (n - 1 - k) + 2 - (deep - wide) * zoom)
    return (k >= 0) & (k < n) & (u > -left) & (u < right)


def smooth(a, s):
    k = np.exp(-np.arange(-int(3 * s), int(3 * s) + 1) ** 2 / 2 / s ** 2)
    k /= k.sum()
    for axis in (0, 1):
        a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, len(k) // 2, "edge"), k, "valid"), axis, a)
    return a


class Ground:
    """One cell. `flat`: ground codes at 1x without anything on it; `house`: a House to draw the objects on."""

    def __init__(self, part, corner, deep, wide, partial=False):
        self.small = codes(part)
        h, w = self.small.shape
        self.h, self.w, self.corner = h, w, corner
        inside = lot(w, h, corner, deep, wide)
        self.agree = ((self.small != 0) == inside).mean()
        thing = ~np.isin(self.small, GROUND) & (self.small != 0)
        if partial:
            self.small[inside & (self.small == 0)] = NONE
            thing &= self.small != NONE
        self.flat = spread(np.where(inside, np.where(thing, 0, self.small), 0), inside & (thing | (self.small == 0)))
        self.house = House(0, corner[0], h, h + .75, w)
        self.house.code = self.enlarge(deep, wide)

    def enlarge(self, deep, wide):
        c = self.house
        h1, w1 = self.flat.shape
        kinds = [k for k in np.unique(self.flat) if k]
        # Votes of the 1x pixels in a box of ground around every 4x pixel.
        ys, xs = np.nonzero(self.flat)
        vals = self.flat[ys, xs]
        u, v = xs + .5 - self.corner[0], 2 * (self.h - ys - .5)
        p1, q1 = (v - u) / 2, (v + u) / 2
        p, q = c.ground()
        p, q = np.clip(p, .25, deep - .25), np.clip(q, .25, wide - .25)
        # Everything lies on a lattice of quarter steps, so a table is enough.
        n = 8
        size = (int((deep + 4) * n), int((wide + 4) * n))
        table = {}
        for k in kinds:
            t = np.zeros(size)
            t[((p1[vals == k] + 2) * n).astype(int), ((q1[vals == k] + 2) * n).astype(int)] = 1
            table[k] = np.pad(t.cumsum(0).cumsum(1), ((1, 0), (1, 0)))

        def count(k, dp, dq):
            def clamp(v, top):
                return np.clip(np.round(v * n).astype(int), 0, top)
            a, b = clamp(p + 2 - dp, size[0]), clamp(p + 2 + dp, size[0])
            c0, d = clamp(q + 2 - dq, size[1]), clamp(q + 2 + dq, size[1])
            t = table[k]
            return t[b, d] - t[a, d] - t[b, c0] + t[a, c0]
        votes = {}
        for name, dp, dq in (("box", 1, 1), ("p", .25, 2), ("q", 2, .25)):
            votes[name] = np.stack([count(k, dp, dq) for k in kinds])
        pure_p = votes["p"].max(0) / np.maximum(votes["p"].sum(0), 1)
        pure_q = votes["q"].max(0) / np.maximum(votes["q"].sum(0), 1)
        lines = np.where(pure_p >= pure_q, votes["p"].argmax(0), votes["q"].argmax(0))
        lines = np.where(np.abs(pure_p - pure_q) < .01, votes["box"].argmax(0), lines)
        kinds = np.array(kinds)
        out = kinds[lines]
        return np.where(outline(c.px, c.py, self.corner[0], c.h, deep, wide, 4), out, 0)

    def hide_black(self, small_house, big_house):
        """Black lies under the building. Where only our building leaves it open, the ground goes on."""
        c = self.house
        seen = (self.small == 1) & (small_house[:self.h, :self.w] == 0)
        near = np.kron(sum(np.roll(seen, (a, b), (0, 1)) for a in (-1, 0, 1) for b in (-1, 0, 1)) > 0, np.ones((4, 4), bool))
        near = np.pad(near, ((0, 3), (0, 0)), "edge")[:c.h]
        black = (c.code == 1) & (big_house[:c.h, :c.w] == 0) & ~near
        if (c.code > 1).any():
            c.code = spread(np.where(c.code == 1, 0, c.code), c.code == 1) * black + c.code * ~black
        return int(black.sum())

    def rough(self, kinds, box=None, boost=1.5, seed=3):
        """Grass, soil and wheel tracks have soft, wavy borders where they meet. kinds: what is loose like that, box: a part of
        the cell (1x) where the loose kinds may also lie on other ground. Thin tracks need some boost."""
        c = self.house
        loose = [k for k in kinds if (self.small == k).any()]
        if not loose:
            return self
        rng = np.random.default_rng(seed)
        every = [k for k in np.unique(self.flat) if k]
        yy, xx = np.mgrid[:c.h, :c.w]

        def wave(s, size):
            a = smooth(rng.normal(size=(c.h, c.w)), s)
            return a / a.std() * size
        yy = np.clip(np.round(yy + wave(5, 1.2) + wave(1.3, .5)), 0, self.h * 4 - 1).astype(int)
        xx = np.clip(np.round(xx + wave(5, 1.6) + wave(1.3, .7)), 0, c.w - 1).astype(int)
        levels = np.stack([smooth(np.kron(self.flat == k, np.ones((4, 4))).astype(float), 1.7)[yy, xx] * (boost if k == 3 else 1) for k in every])
        best = np.array(every)[levels.argmax(0)]
        where = np.isin(best, loose) & np.isin(c.code, loose)
        if box:
            x0, y0, x1, y1 = [v * 4 for v in box]
            within = np.zeros(where.shape, bool)
            within[y0:y1, x0:x1] = True
            where |= within & np.isin(best, (*loose, 8)) & np.isin(c.code, (*loose, 8))
        c.code[where] = best[where]
        return self

    # --- things on the ground ---
    def pickets(self, skip=()):
        """Every upright line of wood pixels becomes a post."""
        wood = np.isin(self.small, MATS["fence"])
        for x in range(self.w):
            y = 0
            while y < self.h:
                n = 0
                while y + n < self.h and wood[y + n, x]:
                    n += 1
                if n and not any(a <= x < c and b <= y < d for a, b, c, d in skip):
                    self.post(x, y, n)
                y += max(n, 1)
        return self

    def post(self, x, y, n):
        code, x, y, m = self.house.code, x * 4, y * 4, MATS["fence"]
        code[y + 1:y + n * 4 + 1, x:x + 2], code[y + 1:y + n * 4 + 1, x + 2:x + 4] = m[L], m[R]
        code[y:y + 2, x + 1:x + 3] = code[y + 1:y + 3, x:x + 4] = m[T]
        code[y + 3, x + 1:x + 3] = m[T]

    def greenery(self, seed=1):
        """Hedges and bushes: the three greens of the 1x sprite with soft, wavy borders."""
        if not np.isin(self.small, GREEN).any():
            return self
        rng = np.random.default_rng(seed)
        c = self.house

        def wave(s, size):
            a = smooth(rng.normal(size=(c.h, c.w)), s)
            return a / a.std() * size
        yy, xx = np.mgrid[:c.h, :c.w]
        yy = np.clip(np.round(yy + wave(6, 1.8) + wave(1.2, .35)), 0, self.h * 4 - 1).astype(int)
        xx = np.clip(np.round(xx + wave(6, 1.8) + wave(1.2, .35)), 0, c.w - 1).astype(int)
        levels = [smooth(np.kron(self.small == k, np.ones((4, 4))).astype(float), 1.9)[yy, xx] for k in GREEN]
        ok = sum(levels) > .5
        c.code[ok] = np.array(GREEN)[np.argmax(levels, 0)][ok]
        return self
