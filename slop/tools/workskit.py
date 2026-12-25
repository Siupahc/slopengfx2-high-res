"""Machinery on top of housekit: pipes, balls, turned shapes, girders, insulators, ladders. Units are pixels of the 1x sprite.

Places are given as p, q on the ground. `on(x, y)` turns a point of the picture (relative to the cell) into p, q.
"""
import numpy as np

from housekit import L, MATS, R, T, House, Wall, px
from shapekit import RGB, paint

# Colours that upstream uses in some industry sheets without recolouring them.
RGB.update({300: (104, 64, 24), 301: (156, 136, 80), 302: (196, 180, 136), 310: (32, 32, 32), 320: (28, 28, 28)})
MATS.update({"sand": (300, 301, 302), "soot": (310, 310, 310)})


class Works(House):
    skin = "tin"
    off = 0, 0  # taken off all points of poly and stroke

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

    def turned(self, p, q, profile, what="alt", top=None, ramp=(-.45, .6), degrees=False):
        """A round thing whose radius changes: profile is [(z, r), ...]. degrees: what(u, z) gets angles as u (0 is towards us)."""
        zs, rs = zip(*profile)
        x, y = self.spot(p, q)
        lo, hi = px(zs[0]), px(zs[-1])
        d = self.px + .5 - x
        for n in range((hi - lo) * 4 + 1):  # one filled oval on top of the other, in quarters of a row
            z = lo + n / 4
            r = max(np.interp(z / 4, zs, rs) * 4, .1)
            u, v = d / r, (self.py + .5 + z - y) / (r / 2)
            ok = u ** 2 + v ** 2 < 1
            if not ok.any():
                continue
            a = np.arcsin(np.clip(u, -1, 1))
            a = np.degrees(np.where(v < 0, np.pi - a, a)) if degrees else np.round(a * r)
            face = paint(what)(a, np.full(d.shape, z), R)
            tones = np.where(u < ramp[0], L, np.where(u > (2 if ramp[1] is None else ramp[1]), T, R))
            code = np.where(tones == R, face, 0)
            for t in (L, T):
                code = np.where(tones == t, paint(what)(a, np.full(d.shape, z), t), code)
            self._put(ok, np.float64(z), code)
        if top:
            self.hole(p, q, rs[-1], zs[-1], top, T)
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

    def poly(self, points, mat, tone=R):
        """A flat piece given by its outline on the picture; the last one drawn is in front."""
        from PIL import Image, ImageDraw
        k = 4
        im = Image.new("L", (self.w * k, self.h * k))
        ImageDraw.Draw(im).polygon([((x - self.off[0]) * 4 * k, (y - self.off[1]) * 4 * k) for x, y in points], fill=255)
        ok = np.asarray(im.resize((self.w, self.h), Image.BOX)) >= 128
        self.layer()._put(ok, np.float64(0), np.full(ok.shape, MATS[mat][tone] if isinstance(mat, str) else mat))
        return self

    def stroke(self, points, w, mat, tone=R):
        """A line of even width through points of the picture."""
        for (xa, ya), (xb, yb) in zip(points, points[1:]):
            n = np.hypot(xb - xa, yb - ya)
            u, v = (yb - ya) / n * w / 2, -(xb - xa) / n * w / 2
            self.poly([(xa - u, ya - v), (xb - u, yb - v), (xb + u, yb + v), (xa + u, ya + v)], mat, tone)
        if w > 1.5:  # round joints
            for x, y in points[1:-1]:
                a = np.linspace(0, 2 * np.pi, 24, endpoint=False)
                self.poly([(x + np.cos(k) * w / 2, y + np.sin(k) * w / 2) for k in a], mat, tone)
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


def melt(c, sheet, cell, box, s=1.5, skip=(), where=None, outline=None):
    """Enlarges painted spots without shape of their own (flames, foam, smoke, soil): every colour of the 1x overlay keeps its
    place and its exact value, only the borders become round. sheet: "industries/temperate/64/oilrig", cell: its corner in the
    sheet, box: x, y, w, h within the cell. skip: colours to leave out.
    outline: blur of the outer edge, for flames, where every pixel has its own colour."""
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
    if outline:
        best = np.where(blur(np.kron(key > 0, np.ones((4, 4))).astype(float), outline) > .4, kinds[1:][level[1:].argmax(0)], 0)
    ys, xs = np.nonzero(best)
    ok = (ys + y * 4 < c.h) & (xs + x * 4 < c.w)
    ys, xs = ys[ok], xs[ok]
    if where is not None:
        ok = where[ys + y * 4, xs + x * 4]
        ys, xs = ys[ok], xs[ok]
    v = best[ys, xs] - 1
    c.over[ys + y * 4, xs + x * 4] = np.stack([v >> 16, v >> 8 & 255, v & 255, np.full(v.shape, 255)], 1)
    return c


def flow(c, sheet, cell, path, w, only=lambda v: v[..., 0] > 240):
    """A glowing stream: an even band along a path of the picture, whose colours are upstream's own at each place of it."""
    from pathlib import Path

    from PIL import Image
    a = np.asarray(Image.open(Path(__file__).resolve().parents[2] / f"graphics/{sheet}_overlaynormal.png").convert("RGBA")).astype(int)
    a = a[cell[1]:, cell[0]:][:c.h // 4, :c.w // 4]
    ys, xs = np.nonzero((a[..., 3] > 0) & only(a))
    x, y = (c.px + .5) / 4 + c.off[0], (c.py + .5) / 4 + c.off[1]
    best = np.full(x.shape, 9.)
    qx, qy = np.zeros(x.shape), np.zeros(x.shape)
    for (xa, ya), (xb, yb) in zip(path, path[1:]):
        dx, dy = xb - xa, yb - ya
        t = np.clip(((x - xa) * dx + (y - ya) * dy) / (dx * dx + dy * dy), 0, 1)
        d = np.hypot(x - xa - t * dx, y - ya - t * dy)
        near = d < best
        best, qx, qy = np.where(near, d, best), np.where(near, xa + t * dx, qx), np.where(near, ya + t * dy, qy)
    for j, i in zip(*np.nonzero(best < w / 2)):
        # A little sideways too, so that the middle and the rims differ.
        k = np.argmin((xs + .5 + c.off[0] - qx[j, i] * .6 - x[j, i] * .4) ** 2 + (ys + .5 + c.off[1] - qy[j, i] * .6 - y[j, i] * .4) ** 2)
        c.over[j, i] = (*a[ys[k], xs[k], :3], 255)
    return c


def slope(s):
    """A low pitched roof, blunt at the ridge. s: 0 to 1 across."""
    return np.minimum((1 - np.abs(2 * np.clip(s, 0, 1) - 1)) * 1.12, 1)


def humps(c, spans, a0, a1, z, rise, along="p", step=4., pane=2.6, mat="alt", glass="roof", ends=True):
    """A row of low pitched roofs side by side, ridges along p or q, each slope a row of roof lights.
    spans: [(b0, b1), ...] across. Lights are dark on the left slopes, grey on the right ones."""
    m, g = MATS[mat], MATS[glass]

    def split(p, q):
        a, b = (p, q) if along == "p" else (q, p)
        lo, hi = np.zeros(p.shape), np.ones(p.shape)
        for b0, b1 in spans:
            here = (b >= b0) & (b <= b1)
            lo, hi = np.where(here, b0, lo), np.where(here, b1, hi)
        return a, (b - lo) / (hi - lo), hi - lo

    def height(p, q):
        _, s, _ = split(p, q)
        return z + slope(s) * rise

    def cover(p, q):
        a, s, w = split(p, q)
        near = s < .5
        t = np.where(near, s, 1 - s) * 2
        left = near == (along == "p")
        k = (a - a0) % step
        out = np.where(left, m[R], m[T])
        light = (k > step - pane) & (t > .16) & (t < .84)
        out = np.where(light, np.where(left, g[L], g[R]), out)
        out[light & (np.abs(k - step + pane / 2) < .13)] = m[R] if along == "q" else m[L]
        rim = ~light & (k > step - pane - .3) & (t > .1) & (t < .9)
        out[rim] = m[L]
        out[~light & (k < .3) & (t > .1) & (t < .9)] = m[T]
        out[(t > .84) & (t < .9)] = m[L]
        out[t > .95] = m[T]
        out[t < .06] = m[L]
        if ends:
            out[(a < a0 + .4) | (a > a1 - .4)] = m[T]
        return out
    b0, b1 = spans[0][0], spans[-1][1]
    return c.surface(*((a0, a1, b0, b1) if along == "p" else (b0, b1, a0, a1)), height, cover)


def hump_face(face, spans, z, rise):
    """The end wall under `humps`, cut off along its outline."""
    def f(u, zz, tone):
        v = (u + .5) / 4
        t = np.full(v.shape, -1.)
        for b0, b1 in spans:
            t = np.where((v >= b0) & (v <= b1), z + .6 + slope((v - b0) / (b1 - b0)) * rise, t)
        out = np.array(face(u, zz, tone))
        out[zz / 4 > t] = -1
        return out
    return f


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


def soft(c, sheet, cell, where, source, s=3.):
    """Light and shade of round things: upstream's own overlay, enlarged without steps. where: the 4x pixels that get it,
    source(x, y): the pixels of the 1x cell it may be taken from, so that neighbours do not mix."""
    from pathlib import Path

    from PIL import Image
    a = np.asarray(Image.open(Path(__file__).resolve().parents[2] / f"graphics/{sheet}_overlayshading.png").convert("RGBA")).astype(float)
    full = np.zeros((c.h // 4 + 1, c.w // 4, 4))
    part = a[cell[1]:cell[1] + full.shape[0], cell[0]:cell[0] + full.shape[1]]
    full[:part.shape[0], :part.shape[1]] = part
    y, x = np.mgrid[:full.shape[0], :full.shape[1]]
    ok = (full[..., 3] > 0) & source(x + .5, y + .5)
    top, low = [blur(np.kron(v, np.ones((4, 4))), s)[:c.h, :c.w] for v in (np.where(ok, full[..., 0], 0), ok.astype(float))]
    far_top, far_low = [blur(np.kron(v, np.ones((4, 4))), 9.)[:c.h, :c.w] for v in (np.where(ok, full[..., 0], 0), ok.astype(float))]
    grey = np.where(low > .25, top / np.maximum(low, 1e-6), far_top / np.maximum(far_low, 1e-6))
    where = where & (c.code > 0) & (far_low > 1e-4)
    c.tint[where] = np.clip(np.round(grey[where] / 8) * 8, 0, 255)
    return c


def pylon(c, p, q, z0, z1, w=7., post=1., panel=8., mat="metal", sides="rlLR"):
    """A square lattice mast; p, q: its front corner."""
    def cross(a, b):
        n = max(int(round((z1 - z0) / panel)), 1)
        h = (z1 - z0) / n
        for k in range(n):
            lo, hi = z0 + k * h, z0 + (k + 1) * h
            c.pipe([(*a, lo + .4), (*b, hi - .4)], .35, mat, split=-.2).pipe([(*b, lo + .4), (*a, hi - .4)], .35, mat, split=-.2)
    m, e = post / 2, w - post / 2
    faces = {"r": ((p + e, q + m), (p + e, q + e)), "l": ((p + m, q + e), (p + e, q + e)), "L": ((p + m, q + m), (p + e, q + m)), "R": ((p + m, q + m), (p + m, q + e))}
    for s in sides:
        cross(*faces[s])
        for v in faces[s]:
            c.b(v[0] - m, v[0] + m, v[1] - m, v[1] + m, z0, z1, mat)
    return c
