"""Machinery on top of housekit: pipes, balls, turned shapes, girders, insulators, ladders. Units are pixels of the 1x sprite.

Places are given as p, q on the ground. `on(x, y)` turns a point of the picture (relative to the cell) into p, q.
"""
import numpy as np

from housekit import L, MATS, R, T, House, Wall, px
from shapekit import RGB

# Colours that upstream uses in some industry sheets without recolouring them.
RGB.update({300: (104, 64, 24), 301: (156, 136, 80), 302: (196, 180, 136), 310: (32, 32, 32), 320: (28, 28, 28)})
MATS.update({"sand": (300, 301, 302), "soot": (310, 310, 310)})


class Works(House):
    def on(self, x, y, z=0):
        """The point at height z that is seen at x, y."""
        a, b = self.fx / 4 - x, 2 * (self.fy / 4 - y - z)
        return (b + a) / 2, (b - a) / 2

    def see(self, x, y, z):
        """The same as a whole point, for pipes."""
        return (*self.on(x, y, z), z)

    def spot(self, p, q, z=0):
        """Where a point is seen, in 4x pixels."""
        return self.fx + (q - p) * 4, self.fy - (p + q) * 2 - z * 4

    def pipe(self, points, r=.5, mat="metal", split=.3, bias=None):
        """A round pipe through points (p, q, z), lit from the upper right."""
        m, k = MATS[mat], r * 4
        x, y = self.px + .5, self.py + .5
        best = np.full(x.shape, 9.)
        light, depth = np.zeros(x.shape), np.zeros(x.shape)
        pts = [(*self.spot(*v), v[2] * 4) for v in points]
        for (xa, ya, za), (xb, yb, zb) in zip(pts, pts[1:]):
            dx, dy = xb - xa, yb - ya
            t = np.clip(((x - xa) * dx + (y - ya) * dy) / max(dx * dx + dy * dy, 1e-6), 0, 1)
            u, v = (x - xa - t * dx) / k, (y - ya - t * dy) / k
            d = np.hypot(u, v)
            near = d < best
            best = np.where(near, d, best)
            light = np.where(near, (u - v) * .707, light)
            depth = np.where(near, za + t * (zb - za), depth)
        code = np.where(light > split, m[T], np.where(light < -split, m[L], m[R]))
        self._put(best < 1, depth + (k if bias is None else bias * 4), code)
        return self

    def ball(self, p, q, z, r, mat="metal", squash=1.):
        (x, y), k, m = self.spot(p, q, z), r * 4, MATS[mat]
        u, v = (self.px + .5 - x) / k, (self.py + .5 - y) / k / squash
        light = (u - v) * .707
        self._put(np.hypot(u, v) < 1, np.float64(z * 4 + k), np.where(light > .3, m[T], np.where(light < -.35, m[L], m[R])))
        return self

    def round(self, p, q, r, z0, z1, what="alt", top="same", ramp=(-.45, .6)):
        """An upright drum. r: half its width on the screen."""
        x, y = self.spot(p, q)
        self.disc(x, y, r * 4, px(z0), px(z1), what, what if top == "same" else top, ramp)
        return self

    def turned(self, p, q, profile, what="alt", top=None, ramp=(-.45, .6)):
        """A round thing whose radius changes: profile is [(z, r), ...]."""
        zs, rs = zip(*profile)
        for k in range(px(zs[0]), px(zs[-1])):
            r = np.interp(k / 4 + .125, zs, rs)
            self.round(p, q, r, max(k - 2, px(zs[0])) / 4, (k + 1) / 4, what, top if k == px(zs[-1]) - 1 else None, ramp)
        return self

    def ring(self, p, q, r, z, what="alt", tone=None, w=.75, back=True, front=True):
        """A flat ring, seen from above."""
        x, y = self.spot(p, q, z)
        u, v = (self.px + .5 - x) / 4, (self.py + .5 - y) / 2
        d = np.hypot(u, v)
        ok = (d < r) & (d >= r - w) & ((v < 0) & back | (v >= 0) & front)
        self._put(ok, np.float64(z * 4 + .5), np.full(ok.shape, MATS[what][T if tone is None else tone]))
        return self

    def hole(self, p, q, r, z, what="base", tone=L):
        return self.ring(p, q, r, z, what, tone, w=99)

    def insulator(self, p, q, z0, z1, r=2.3, shed="wood", core="metal", step=2, cap=True):
        """Porcelain discs on a rod, under a round cap."""
        def disc(u, z, tone):
            return np.where(np.abs(u) < r * 4.2, MATS[shed][tone], MATS[core][L])
        if cap:
            z1 -= r * 1.6
        for z in np.arange(z0, z1 - .1, step):
            self.round(p, q, r * .7, z, min(z + step, z1), core, ramp=(-.3, .3))
            self.round(p, q, r, z + step * .35, z + step * .8, disc, ramp=(-.3, .3))
            self.round(p, q, r, z + step * .35 - .25, z + step * .35, core, None, ramp=(2, None))
        if cap:
            self.turned(p, q, [(z1, r * .95), (z1 + r * .5, r * 1.05), (z1 + r, r * .9), (z1 + r * 1.6, r * .35)], core, core, ramp=(-.3, .3))
            self.round(p, q, r * .3, z1 + r * 1.6, z1 + r * 2.1, "soot")
        return self

    def truss(self, a, b, high, w=.75, n=3, mat="metal", thin=.3, zigzag=True):
        """A girder of two chords, high apart, along p or q from a = (p, q, z) to b."""
        for z in (0, high - w):
            self.bar((a[0], a[1], a[2] + z), (b[0], b[1], b[2] + z), w, mat)
        for k in range(n):
            s, t = k / n, (k + 1) / n
            u, v = [tuple(a[i] + (b[i] - a[i]) * f + (w / 2 if i < 2 else 0) for i in range(3)) for f in (s, t)]
            lo, hi = (w / 2, high - w / 2)
            if k % 2 and zigzag:
                lo, hi = hi, lo
            self.pipe([(u[0], u[1], u[2] + lo), (v[0], v[1], v[2] + hi)], thin, mat)
        return self

    def bar(self, a, b, w=.75, mat="metal", h=None):
        """A square beam along p, q or z. a, b: its near lower edge."""
        h = w if h is None else h
        lo, hi = [min(s, t) for s, t in zip(a, b)], [max(s, t) for s, t in zip(a, b)]
        size = [w, w, h]
        hi = [t if t - s > 1e-6 else s + n for s, t, n in zip(lo, hi, size)]
        self.b(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], mat)
        return self

    def log(self, p, q, z, n, r, mat="alt", heart="main", along="p"):
        """A trunk from its front end (middle at p, q, z), n long along p (or q), its near end towards us."""
        a, b = (p, q, z), (p + n, q, z) if along == "p" else (p, q + n, z)
        self.pipe([a, b], r * 1.26, mat, bias=r)
        x, y = self.spot(*a)
        s = 1 if along == "p" else -1
        u = (self.px + .5 - x) / 4 * s
        v = -((self.py + .5 - y) / 4 + u / 2)
        d, m, e = np.hypot(u, v) / r, MATS[mat], MATS[heart]
        code = np.where(d > .8, m[T], np.where(d > .55, e[T], np.where(d > .3, e[R], e[T])))
        self._put(d < 1, np.float64(z * 4 + r * 5), code)
        return self

    def pile(self, ends, n, r, foot, mat="alt", heart="main"):
        """Trunks along p, given by where their front ends are seen (x, y). foot: the one that lies on the ground."""
        fx, fy = foot[0], foot[1] + r
        for x, y in ends:
            z, back = fy - (x - fx) / 2 - y, 0
            if z < r:
                back, z = z - r, r
            p, q = self.on(x, y, z)
            self.log(p, q, z, n, r, mat, heart)
        return self

    def ladder(self, p, q, along, z0, z1, w=1.25, mat="metal", step=1, rail=.25):
        """Two uprights and rungs, flat on a wall. along: "p" or "q"."""
        f = Wall(None).e(0, w, step=99, width=rail, z0=z0, z1=z1, mat=mat).r(w - rail, w, z0, z1, mat, T)
        for z in np.arange(z0 + .5, z1, step):
            f.r(0, w, z, z + .25, mat)
        if along == "p":
            self.wall(*self.at(px(p + w), px(q)), *self.at(px(p), px(q)), px(z0), px(z1), f, L, "back")
        else:
            self.wall(*self.at(px(p), px(q)), *self.at(px(p), px(q + w)), px(z0), px(z1), f, R)
        return self

    def low_roof(self, p0, p1, q0, q1, z, h=1, w=1.5, mat="roof", seams=()):
        """A flat roof whose four edges slope down. seams: dark joints (q) along p."""
        m = MATS[mat]

        def height(p, q):
            return z + h * np.minimum(np.minimum.reduce([p - p0, p1 - p, q - q0, q1 - q]) / w, 1)

        def cover(p, q):
            d = np.stack([q - q0, p - p0, p1 - p, q1 - q])
            k = d.argmin(0)
            out = np.where(d.min(0) >= w, m[T], np.array([m[L], m[R], m[L], m[R]])[k])
            for s in seams:
                out[np.abs(q - s) < .3] = m[L]
            return out
        return self.surface(p0, p1, q0, q1, height, cover)


def grille(f, u0, u1, z0, z1, step=1, mat="alt", tone="other", w=.5):
    """Louvres: level slats."""
    for z in np.arange(z0, z1 - .1, step):
        f.r(u0, u1, z, z + w, mat, tone)
    return f


def ribs(f, u0, u1, step, z0, z1, mat="alt", w=.5, tone="other"):
    """Upright joints of sheeting or boards."""
    return f.e(u0, u1, step, w, z0, z1, mat, tone)


def blur(a, s):
    k = np.exp(-np.arange(-int(3 * s), int(3 * s) + 1) ** 2 / 2 / s ** 2)
    k /= k.sum()
    for axis in (0, 1):
        a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, len(k) // 2), k, "valid"), axis, a)
    return a


def melt(c, sheet, cell, box, s=1.5, skip=(), where=None):
    """Enlarges painted spots without shape of their own (flames, foam, smoke, soil): every colour of the 1x overlay keeps its
    place and its exact value, only the borders become round. sheet: "industries/temperate/64/oilrig", cell: its corner in the
    sheet, box: x, y, w, h within the cell. skip: colours to leave out."""
    from pathlib import Path

    from PIL import Image
    a = np.asarray(Image.open(Path(__file__).resolve().parents[2] / f"graphics/{sheet}_overlaynormal.png").convert("RGBA"))
    x, y, w, h = box
    a = a[cell[1] + y:cell[1] + y + h, cell[0] + x:cell[0] + x + w]
    key = np.where(a[..., 3] > 0, a[..., :3].astype(int) @ (65536, 256, 1) + 1, 0)
    for v in skip:
        key[key == v[0] * 65536 + v[1] * 256 + v[2] + 1] = 0
    kinds = np.unique(key)
    level = np.stack([blur(np.kron(key == k, np.ones((4, 4))).astype(float), s) for k in kinds])
    level[0] -= .08  # small spots would vanish
    best = kinds[level.argmax(0)]
    ys, xs = np.nonzero(best)
    ok = (ys + y * 4 < c.h) & (xs + x * 4 < c.w)
    ys, xs = ys[ok], xs[ok]
    if where is not None:
        ok = where[ys + y * 4, xs + x * 4]
        ys, xs = ys[ok], xs[ok]
    v = best[ys, xs] - 1
    c.over[ys + y * 4, xs + x * 4] = np.stack([v >> 16, v >> 8 & 255, v & 255, np.full(v.shape, 255)], 1)
    return c


class Shed(Wall):
    """A wall with doorways (u0, u1, height): dark floor inside, the inner side of the wall behind it."""

    def __init__(self, base, doors, inside="alt"):
        super().__init__()
        self.ops, self.glazing, self.doors, self.inside = base.ops, base.glazing, doors, inside

    def open(self):
        return Shed(super().open(), self.doors, self.inside)

    def __call__(self, u, z, tone):
        out = np.array(super().__call__(u, z, tone))
        v, w = (u + .5) / 4, (z + .5) / 4
        for a, b, h in self.doors:
            here = (v >= a) & (v < b) & (w < h)
            out[here] = MATS[self.inside][R if tone == L else L]
            out[here & (w < b - v)] = MATS["base"][0]
        return out


def boards(step=3., w=.75, start=1., mat="alt", tone="other", length=60, joint=True):
    """Upright boarding with battens."""
    f = Wall(mat).e(start, length, step, w, 0, 99, mat, tone)
    if joint:
        f.e(start - .25, length, step, .25, 0, 99, mat, T)
    return f
