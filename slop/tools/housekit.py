"""Town buildings on top of shapekit, measured in pixels of the 1x sprite (quarters are 4x pixels).

A building is written once and drawn in its three stages. In stage 1 the glass is gone and there is no roof, so one looks
through the windows at the far walls, as in upstream's sprites. Stage 2 is the foundation, mostly with a drawing of its own.
"""
import numpy as np

import shapekit
from shapekit import L, MATS, R, T, Cell, Face  # noqa: F401 (models import them from here)


def px(v):
    return int(round(v * 4))


class Wall(Face):
    """A face in 1x units. What is marked as glazing disappears in stage 1."""

    def __init__(self, mat="alt", tone=None):
        super().__init__(mat, tone)
        self.glazing = []

    def r(self, u0, u1, z0, z1, mat, tone=None):
        return self.rect(px(u0), px(u1), px(z0), px(z1), mat, tone)

    def e(self, u0, u1, step, width, z0, z1, mat, tone=None):
        for u in np.arange(u0, u1 - 1e-6, step):
            self.r(u, u + width, z0, z1, mat, tone)
        return self

    def glass(self, u0, u1, z0, z1, nx=1, nz=1, frame="wood", border=True, tone=None):
        """Panes with bars one pixel wide, light along the bottom, as on upstream's 4x houses."""
        a, b, c, d = px(u0), px(u1), px(z0), px(z1)
        first = len(self.ops)
        self.rect(a, b, c, d, "glass", tone)
        if frame:
            for k in range(1, nx):
                u = a + round((b - a) * k / nx)
                self.rect(u, u + 1, c, d, frame)
            for k in range(1, nz):
                z = c + round((d - c) * k / nz)
                self.rect(a, b, z, z + 1, frame)
            if border:
                self.rect(a, a + 1, c, d, frame).rect(b - 1, b, c, d, frame, "other").rect(a, b, d - 1, d, frame, "other").rect(a, b, c, c + 1, frame, T)
        self.glazing += range(first, len(self.ops))
        return self

    def win(self, u0, u1, z0, z1, nx=1, nz=1, frame="wood", border=False, wall="alt", deep=.75, sill=.5, wide=0):
        """A window set back into the wall: far reveal, sill (sticking out by `wide`), glass."""
        self.glass(u0, u1 - deep, z0 + sill, z1, nx, nz, frame, border)
        if deep:
            self.r(u1 - deep, u1, z0, z1, wall, "other")
        if sill:
            self.r(u0 - wide, u1 + wide - .25, z0, z0 + sill, wall, T)
        return self

    def band(self, z, h=1, mat="alt", u0=0, u1=99):
        """A moulding: light upper edge, plain face, dark line under it."""
        return self.r(u0, u1, z, z + h, mat).r(u0, u1, z + h - .25, z + h, mat, T).r(u0, u1, z - .25, z, mat, L)

    def open(self):
        out = Wall()
        gone = set(self.glazing)
        for k, op in enumerate(self.ops):
            if k not in gone:
                out.ops.append(op)
            elif op[1] == "glass":
                out.ops.append((op[0], None, None))
        out.ops.pop(0)
        return out


class Painted(Wall):
    """A wall with slanting beams on top of its rectangles."""

    def __init__(self, base, struts):
        super().__init__()
        self.ops, self.glazing, self.struts = base.ops, base.glazing, struts

    def open(self):
        return Painted(super().open(), self.struts)

    def __call__(self, u, z, tone):
        out = np.array(super().__call__(u, z, tone))
        for u0, z0, u1, z1 in self.struts:
            t = (z / 4 - z0) / (z1 - z0)
            on = (t >= 0) & (t <= 1) & (np.abs((u + .5) / 4 - (u0 + t * (u1 - u0))) < .4) & np.isin(out, MATS["alt"])
            out[on] = MATS["wood"][tone]
        return out


def chance(a, b, seed=0):
    """A fixed number from 0 to 1 for every pair of whole numbers."""
    n = (np.floor(a).astype(np.int64) * 73856093 ^ np.floor(b).astype(np.int64) * 19349663 ^ seed * 83492791) & 0x7fffffff
    n = (n ^ n >> 13) * 1274126177 & 0x7fffffff
    return ((n ^ n >> 16) & 0xffff) / 65536


def dashes(w, v, rows=3, share=.34, seed=0):
    """Short dark strokes along w, 4 to 11 pixels long, on every `rows`-th line: the sheeting of upstream's factory roof."""
    a, b = w * 4, v * 4
    line = np.floor(b / rows)
    a = a + chance(line, 7, seed) * 13
    here = chance(a / 13, line, seed)
    return (b % rows < 1) & (here < share) & (a % 13 < 4 + here / share * 7)


def tin(w, v, deep, seed=0):
    """Light and shade of corrugated sheets, as upstream paints them on its coal mine and factory at 4x: ribs four pixels
    apart, a few worn stretches, a strong ridge and a dark lower edge. w: along the ridge, v: down from it, deep: up to where."""
    k = np.floor(w * 4 + 1e-6).astype(int) % 4
    out = np.array([250, 150, 40, 84])[k]
    n = chance(w, 3, seed)
    out = np.where((n < .3) & (v > deep * n * 2) & (v < deep * (n * 2 + .35)), np.array([170, 120, 88, 104])[k], out)
    out = np.where((v > .35) & (v < .85), np.where(k < 2, 255, 40), out)
    return np.where(v > deep - .4, 56, out)


def panels(w, v, deep, seed=0):
    """Smooth sheets between battens: strokes along the ridge, a shadow under it, a light lower edge."""
    out = np.where(dashes(w, v, 3, .4, seed), 72, 128)
    out = np.where((v > .5) & (v < .8), 64, out)
    return np.where((v > deep - .8) & (v < deep - .5), 200, out)


def slates(w, v, deep, seed=0):
    """Courses of slate: broken lines, some slates lighter than others."""
    row = np.floor(v * 4 / 3)
    n = chance(w * 4 / 6 + row % 2 / 2, row, seed + 5)
    out = np.where(n < .16, 196, np.where(n > .84, 72, 128))
    out = np.where(dashes(w, v, 3, .7, seed), 24, out)
    return np.where((v > .5) & (v < .8), 84, out)


SKINS = {"tin": tin, "panels": panels, "slates": slates}


def beams(rails):
    """The base of a timber-framed wall: only its level beams."""
    f = Wall("alt").r(0, 99, 0, 1, "alt", "other")
    for z in rails:
        f.r(0, 99, z, z + .75, "wood").r(0, 99, z + .5, z + .75, "wood", T)
    return f


class House(Cell):
    skin = None  # name of the texture that slopes get, see SKINS

    def __init__(self, stage, x, y, h=96, w=64):
        super().__init__(x, y, int(w * 4), int(h * 4))
        self.stage = stage
        self.over = np.zeros((self.h, self.w, 4), np.uint8)  # goes to *_overlaynormal.png: final colours
        self.tint = np.full((self.h, self.w), -1, np.int16)  # goes to *_overlayshading.png: 0 dark, 255 light, -1 nothing
        self.mixed = False  # where tint says nothing, upstream's own light and shade stays

    def b(self, p0, p1, q0, q1, z0, z1, left="alt", right="same", top="same"):
        """A solid box, the same in every stage."""
        self.box(*map(px, (p0, p1, q0, q1, z0, z1)), left, right, top)
        return self

    def floor(self, p0, p1, q0, q1, z=0, mat="base", tone=T):
        self.box(*map(px, (p0, p1, q0, q1, z, z)), None, None, Face(mat, tone))
        return self

    def rim_(self, p0, p1, q0, q1, z0, z1, w=1, mat="alt", sides="LRlr"):
        v = list(map(px, (p0, p1, q0, q1, z0, z1)))
        w = px(w)
        if "r" in sides:
            self.box(v[1] - w, v[1], *v[2:], mat)
        if "l" in sides:
            self.box(v[0], v[1], v[3] - w, *v[3:], mat)
        if "L" in sides:
            self.box(v[0], v[1], v[2], v[2] + w, *v[4:], mat)
        if "R" in sides:
            self.box(v[0], v[0] + w, *v[2:], mat)
        return self

    def body(self, p0, p1, q0, q1, z0, z1, left, right, mat="alt", roof="roof", rim=1, drop=1, sides="LRlr", inner=None, floor=True):
        """Four walls. Finished: a flat roof `drop` under the edge of the wall. Frame: open to the sky, far walls seen from inside."""
        v = list(map(px, (p0, p1, q0, q1, z0, z1)))
        if self.stage == 0:
            self.box(*v, left if "L" in sides else None, right if "R" in sides else None, None)
            if roof:
                self.box(*v[:4], v[5] - px(drop), v[5] - px(drop), None, None, roof)
            if rim:
                self.rim_(p0, p1, q0, q1, z1 - drop - .25, z1, rim, mat, sides)
            return self
        lo, ro = left.open(), right.open()
        li, ri = inner or (lo, ro)
        w = 4
        if "l" in sides:
            self.wall(*self.at(v[1], v[3] - w), *self.at(v[0], v[3] - w), v[4], v[5], li, L, "back")
        if "r" in sides:
            self.wall(*self.at(v[1] - w, v[2]), *self.at(v[1] - w, v[3]), v[4], v[5], ri, R)
        if "L" in sides:
            self.wall(*self.at(v[1], v[2]), *self.at(v[0], v[2]), v[4], v[5], lo, L, "back")
        if "R" in sides:
            self.wall(*self.at(v[0], v[2]), *self.at(v[0], v[3]), v[4], v[5], ro, R)
        self.rim_(p0, p1, q0, q1, z1 - .25, z1, 1, mat, sides)
        if floor and z0 == 0:
            self.floor(p0, p1, q0, q1)
        return self

    def footing(self, p0, p1, q0, q1, h=1, mat="alt", w=1, sides="LRlr"):
        """Stage 2: a low wall round a black pit."""
        self.floor(p0, p1, q0, q1)
        self.rim_(p0, p1, q0, q1, 0, h, w, mat, sides)
        return self

    def posts(self, places, z0, z1, mat="alt", w=1):
        for p, q in places:
            self.b(p, p + w, q, q + w, z0, z1, mat)
        return self

    def rail(self, p0, q0, p1, q1, z, h=2, step=2, mat="metal"):
        self.railing(*map(px, (p0, q0, p1, q1, z)), px(h), px(step), mat)
        return self

    def mast(self, p, q, z0, z1, mat="metal", foot=True):
        """An aerial: thick below, thin above."""
        if foot:
            self.b(p - .25, p + .75, q - .25, q + .75, z0, z0 + .75, mat)
        a, b, m = px(z0), px(z1), px(z0 + (z1 - z0) * .6)
        self.box(px(p), px(p) + 2, px(q), px(q) + 2, a, m, mat)
        x, y = self.at(px(p), px(q))
        self.wall(x, y, x + 2, y, m, b, mat, R)
        return self

    def aircon(self, p, q, z, n=1, along="p", mat="metal", size=2.25, h=1.25):
        for k in range(n):
            a, b = (p + 3.25 * k, q) if along == "p" else (p, q + 3.25 * k)
            self.b(a, a + size, b, b + size, z, z + h, mat, "same", Face(mat, T).rect(-999, -998, 0, 1, mat))
        return self

    def _put(self, ok, z, code):
        ok = ok & (z >= self.z) & (code >= 0)
        self.over[ok], self.tint[ok] = 0, -1  # what stands in front hides painted pixels too
        super()._put(ok, z, code)

    def plug(self, mat="roof", tone=R):
        """Gaps between roofs that let the background through get a plain colour."""
        empty = np.pad(self.code == 0, 1, constant_values=True)
        out = np.zeros(empty.shape, bool)
        out[0], out[-1], out[:, 0], out[:, -1] = True, True, True, True
        while True:
            more = empty & ~out & (np.roll(out, 1, 0) | np.roll(out, -1, 0) | np.roll(out, 1, 1) | np.roll(out, -1, 1))
            if not more.any():
                break
            out |= more
        self.code[(empty & ~out)[1:-1, 1:-1]] = MATS[mat][tone]
        return self

    def layer(self):
        """Whatever is drawn from now on lies in front of everything so far."""
        self.z -= 4000
        return self

    def put(self, x, y, dp, dq, h, left="alt", right="same", top="same", z=0):
        """A box placed on the picture: x, y is its lowest corner."""
        p, q = self.fx / 4 - x + 2 * (self.fy / 4 - y), x - self.fx / 4 + 2 * (self.fy / 4 - y)
        return self.b(p / 2, p / 2 + dp, q / 2, q / 2 + dq, z, z + h, left, right, top)

    def figure(self, parts, mat="metal", light=1.6, dark=2.6):
        """Sculpture: outlines in 1x units, each lit from the upper right on its own."""
        from PIL import Image, ImageDraw
        for part in parts:
            im = Image.new("L", (self.w, self.h))
            ImageDraw.Draw(im).polygon([(x * 4, y * 4) for x, y in part], fill=1)
            m = np.asarray(im) > 0

            def gone(dx, dy):
                return m & ~np.roll(np.roll(m, dy, 0), dx, 1)
            tone = np.full(m.shape, MATS[mat][R])
            for k in range(1, int(dark) + 1):
                tone[gone(k, 0) | gone(k // 2, -k)] = MATS[mat][L]
            for k in range(1, int(light) + 1):
                tone[gone(0, k) | gone(-k, 0)] = MATS[mat][T]
            self.layer()._put(m, 0, tone)
        return self

    def dye(self, where, rgb):
        self.over[where] = (*rgb, 255)
        return self

    def ground(self):
        """p and q (1x units) of every pixel, seen as a point on the ground."""
        u, v = self.px + .5 - self.fx, 2 * (self.fy - self.py - .5)
        return (v - u) / 8, (v + u) / 8

    def beam(self, a, b, mat="metal", rows=(T, R, L)):
        """A straight bar between two points (p, q, z), one 4x row per entry of `rows`."""
        (xa, ya), (xb, yb) = (self.at(px(v[0]), px(v[1])) for v in (a, b))
        ya, yb = ya - a[2] * 4, yb - b[2] * 4
        if xa > xb:
            xa, ya, xb, yb = xb, yb, xa, ya
        return self.strip(xa / 4, ya / 4, xb / 4, yb / 4, [MATS[mat][t] for t in rows])

    def strip(self, x0, y0, x1, y1, rows):
        """A band between two points of the picture. rows: palette numbers from top to bottom, one per 4x row."""
        x = self.px + .5
        line = np.floor(y0 * 4 + (x - x0 * 4) * (y1 - y0) / (x1 - x0))
        k = (self.py - line).astype(int)
        code = np.array([*rows, -1])[np.where((k >= 0) & (k < len(rows)), k, len(rows))]
        self._put((x >= x0 * 4) & (x < x1 * 4), 0, code)
        return self

    def surface(self, p0, p1, q0, q1, height, what, fine=.12, tint=None):
        """A roof of any shape, in 1x units: height(p, q) gives z (or nan for a hole), what(p, q) the palette numbers, -1 for nothing.
        tint(p, q): light and shade on top."""
        columns = np.arange(self.w)
        for p in np.arange(p0 * 4, p1 * 4, fine):
            q = p + (columns + .5 - self.fx)
            ok = (q >= q0 * 4) & (q < q1 * 4)
            if not ok.any():
                continue
            c, q = columns[ok], q[ok]
            z = np.asarray(height(np.full(q.shape, p / 4), q / 4), float) * 4
            code = np.asarray(what(np.full(q.shape, p / 4), q / 4))
            row = np.floor(self.fy - (p + q) / 2 - np.nan_to_num(z)).astype(int)
            ok = (row >= 0) & (row < self.h) & (code >= 0) & ~np.isnan(z)
            c, row, z, code = c[ok], row[ok], z[ok], code[ok]
            front = z >= self.z[row, c]
            self.code[row[front], c[front]], self.z[row[front], c[front]] = code[front], z[front]
            self.over[row[front], c[front]], self.marks[row[front], c[front]] = 0, self.mark
            self.tint[row[front], c[front]] = tint(np.full(front.sum(), p / 4), (p + (c[front] + .5 - self.fx)) / 4) if tint else -1
        return self

    def tube(self, x, y, r, z0, z1, what="alt", top="roof", ramp=(-.45, None)):
        """A round thing, placed on the picture: x, y is the middle of its foot."""
        self.disc(px(x), px(y), px(r), px(z0), px(z1), what, top, ramp)
        return self

    def wire(self, points, mat="metal", tone=R, w=1):
        """A thin line between points (p, q, z)."""
        self.line([(*self.at(px(p), px(q)), px(z)) for p, q, z in points], mat, tone, w)
        return self

    # --- pitched roofs ---
    def texture(self, along, ridge, a0, lo, hi, skin=None, bare=(), seed=0):
        """The skin of a pitched roof as a function of p, q for `surface`. ridge, lo, hi: across. bare: edges (from, to) along the
        ridge that stay plain."""
        paint = SKINS[skin or self.skin]
        self.mixed = True

        def tint(p, q):
            a, b = (p, q) if along == "p" else (q, p)
            near = b < ridge
            v, deep = np.where(near, ridge - b, b - ridge), np.where(near, ridge - lo, hi - ridge)
            out = paint(a - a0, v, deep, seed + 1)
            if along == "p":  # the far slope is seen almost edge-on
                out = np.where(near, out, np.where(out > 150, 176, np.where(out < 90, 100, 128)))
            for x0, x1 in bare:
                out[(a >= x0) & (a < x1)] = 128
            out[np.abs(b - ridge) < .3] = 150
            return out
        return tint

    def felt(self, p0, p1, q0, q1, z, along="p", step=4., mat="roof", seed=0):
        """A flat roof at height z in strips of roofing felt: a dark and a light line at every joint, some strokes and patches."""
        self.mixed = True
        u, v = self.px + .5 - self.fx, 2 * (self.fy - self.py - .5 - z * 4)
        p, q = (v - u) / 8, (v + u) / 8
        ok = np.isin(self.code, MATS[mat]) & (np.abs(self.z - z * 4) < 2) & (p >= p0) & (p < p1) & (q >= q0) & (q < q1)
        a, b = (p - p0, q - q0) if along == "p" else (q - q0, p - p0)
        strip, k = np.floor(b / step), b % step
        out = np.where(chance(a / 5 + strip * .37, strip, seed + 2) < .25, 100, 128)
        out = np.where(dashes(a, b, 3, .28, seed + 3), 72, out)
        out = np.where(k < .25, 230, np.where(k > step - .25, 20, out))
        cross = (a + strip * 5.3) % 13
        out = np.where((cross < .25) & (k > .25), 30, np.where((cross > .25) & (cross < .5) & (k > .25), 215, out))
        edge = np.minimum.reduce([p - p0, p1 - p, q - q0, q1 - q])
        out = np.where(edge < .5, 76, out)
        self.tint[ok] = out[ok]
        return self

    def shell(self, p0, p1, q0, q1, z, left, right, gl=None, gr=None, mat="alt", inner=None, floor=True, z0=0, edge=None):
        """Four walls up to z. gl, gr: gables on the left or right walls, as the height above z for a list of points
        [(u, extra), ...] or just the height of a symmetric one. Unfinished: open, with a light upper edge."""
        def top(points, n):
            if points is None:
                return lambda u: np.full(u.shape, z * 4.)
            if not isinstance(points, (list, tuple)):
                points = [(0, 0), (n / 2, points), (n, 0)]
            us, hs = zip(*points)
            return lambda u: (z + np.interp((u + .5) / 4, us, hs)) * 4

        def cut(face, high):
            def f(u, zz, tone):
                out, t = np.array(face(u, zz, tone)), high(u)
                if self.stage:
                    out[(zz >= t - (1 if edge is None else 3)) & (out >= 0)] = MATS[edge or mat][T if edge is None else tone]
                out[zz >= t] = -1
                return out
            return f
        tl, tr = top(gl, p1 - p0), top(gr, q1 - q0)
        zz0, zz = px(z0), px(z + 40)
        a, b, c, d = map(px, (p0, p1, q0, q1))
        if self.stage:
            left, right = left.open(), right.open()
            li, ri = inner or (left, right)
            self.wall(*self.at(b, d - 4), *self.at(a, d - 4), zz0, zz, cut(li, tl), L, "back")
            self.wall(*self.at(b - 4, c), *self.at(b - 4, d), zz0, zz, cut(ri, tr), R)
            if floor:
                self.floor(p0, p1, q0, q1, z0)
        self.wall(*self.at(b, c), *self.at(a, c), zz0, zz, cut(left, tl), L, "back")
        self.wall(*self.at(a, c), *self.at(a, d), zz0, zz, cut(right, tr), R)
        return self

    def pitched(self, p0, p1, q0, q1, z, rise, along="p", mat="roof", hip=(0, 0), top=T, trim=None, eave=None, mid=.5, back=L, where=None, skin=None):
        """A roof with a ridge along p or q, whose eaves are the given outline. hip: how far its two ends slope in (front, far).
        trim: material of the board along the gable, eave: of the gutter. where(p, q): cut away the rest. Not drawn before stage 0."""
        if self.stage:
            return self
        m = MATS[mat]
        a0, a1, b0, b1 = (p0, p1, q0, q1) if along == "p" else (q0, q1, p0, p1)

        def split(p, q):
            a, b = (p, q) if along == "p" else (q, p)
            s = (b - b0) / (b1 - b0)
            near, far = s / mid, (1 - s) / (1 - mid)
            ends = (a - a0) / hip[0] if hip[0] else np.full(p.shape, 9.), (a1 - a) / hip[1] if hip[1] else np.full(p.shape, 9.)
            return a, b, near, far, *ends

        def height(p, q):
            h = np.minimum.reduce(split(p, q)[2:]) * rise + z
            return np.where(where(p, q), h, np.nan) if where else h

        def cover(p, q):
            a, b, near, far, e0, e1 = split(p, q)
            low = np.minimum.reduce([near, far, e0, e1])
            front, side = (m[L], m[R]) if along == "p" else (m[R], m[L])
            out = np.where(near == low, front, np.where(e0 == low, side, m[back]))
            w = (b1 - b0) * mid
            ridge = (np.abs(near - far * (1 - mid) / mid) * w < .3) & (low == np.minimum(near, far))
            out[ridge] = m[top]
            if not hip[0]:
                out[a < a0 + .3] = MATS[trim][T] if trim else m[top]
            if eave:
                out[near * w < .3] = MATS[eave][T]
            return out
        skin = skin or self.skin
        self.surface(p0, p1, q0, q1, height, cover, tint=skin and self.texture(along, b0 + (b1 - b0) * mid, a0, b0, b1, skin, [(a0, a0 + .3)]))
        if eave:  # the board under the gutter
            if along == "p":
                self.b(p0, p1, q0, q0 + .25, z - .75, z, eave, None, None)
            else:
                self.b(p0, p0 + .25, q0, q1, z - .75, z, None, eave, None)
        if trim and not hip[0]:
            def board(u, zz, tone):
                s = (u + .5) / 4 / (b1 - b0)
                t = (z + rise * np.minimum(s / mid, (1 - s) / (1 - mid))) * 4
                return np.where((zz < t) & (zz >= t - 3), MATS[trim][tone], -1)
            lo, hi = px(z - 1), px(z + rise)
            if along == "p":
                self.wall(*self.at(px(p0), px(q0)), *self.at(px(p0), px(q1)), lo, hi, board, R)
            else:
                self.wall(*self.at(px(p1), px(q0)), *self.at(px(p0), px(q0)), lo, hi, board, L, "back")
        return self

    def relief(self, p0, p1, q0, q1, height, mat="roof", edge=.6, fine=.1):
        """A roof given by height(p, q) alone: the slopes choose their own tone, sharp creases get a light line."""
        m, d = MATS[mat], .2

        def cover(p, q):
            gp, gq = (height(p + d, q) - height(p - d, q)) / 2 / d, (height(p, q + d) - height(p, q - d)) / 2 / d
            flat = (np.abs(gp) < .06) & (np.abs(gq) < .06)
            along_p = np.abs(gp) >= np.abs(gq)
            out = np.where(flat, m[T], np.where(along_p, np.where(gp > 0, m[R], m[L]), np.where(gq > 0, m[L], m[R])))
            bend = 2 * height(p, q) - height(p + d, q) - height(p - d, q), 2 * height(p, q) - height(p, q + d) - height(p, q - d)
            out[np.maximum(*bend) / d > edge] = m[T]
            return out
        return self.surface(p0, p1, q0, q1, height, cover, fine)

    def chimney(self, p, q, z0, z1, mat="main", w=1.5, pots=1):
        self.b(p, p + w, q, q + w, z0, z1, mat)
        self.b(p - .25, p + w + .25, q - .25, q + w + .25, z1 - 1, z1 - .5, mat)
        for k in range(pots):
            self.b(p + .5, p + w - .5, q + .5, q + w - .5, z1, z1 + .5, "metal", "same", "base")
        return self


def layout(source):
    """Corners and sizes of the cells of a 1x sheet: [[(x, y, w, h) per column] per row]."""
    from PIL import Image
    a = np.asarray(Image.open(source).convert("RGB")).astype(int)
    white = (a >= 252).all(2)

    def runs(line):
        edge = np.flatnonzero(np.diff(np.r_[1, line.astype(int), 1]))
        return [(int(s), int(e - s)) for s, e in zip(edge[::2], edge[1::2])]

    # The first row holds colours, so look for the frame below it.
    cols = runs(white[1:].all(0) | (white[2:40].mean(0) > .97))
    rows = runs(np.r_[True, white[1:, cols[0][0]:cols[0][0] + cols[0][1]].all(1)])
    # Two cells may lack the white line between them.
    low = min(h for _, h in rows)
    rows = [(y + k * (low + 1), low if h == 2 * low + 1 else h) for y, h in rows for k in range(1 + (h == 2 * low + 1))]
    return [[(x, y, w, h) for x, w in cols] for y, h in rows]
