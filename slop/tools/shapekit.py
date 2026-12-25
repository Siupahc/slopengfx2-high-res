"""Draws `*_shape.png` sheets for buildings, the way upstream draws them: flat colours, one per material and direction.

Upstream's `graphics/towns/shapeproc.py` recolours such a sheet and adds bricks, grain, glass and shadows, so everything
this file has to get right is the drawing itself. Lines follow the exact 2:1 steps of upstream's own 4x buildings.

Coordinates, in 4x pixels: p goes from the front corner to the upper left, q to the upper right, z up. A "left" wall runs
along p and faces the lower left, a "right" wall runs along q. On a wall, u counts from its front end and z from the ground.
At one pixel of the picture, whatever has the greatest z is in front.
"""
import numpy as np
from PIL import Image

L, R, T = 0, 1, 2  # left, right and top tones
MATS = {"main": (123, 125, 126), "alt": (34, 36, 37), "roof": (4, 7, 9), "glass": (130, 132, 133), "wood": (200, 202, 203),
        "metal": (178, 179, 180), "pale": (37, 38, 38), "amber": (72, 69, 68), "base": (1, 1, 1), "steel": (16, 18, 19),  # blue-grey, never recoloured
        # Only for *_base_shape.png: ground textures and unpainted wood, which are never recoloured.
        "concrete": (8, 8, 8), "bare": (107, 107, 107), "tarmac": (3, 3, 3), "fence": (108, 109, 110),
        "grass": (82, 82, 82), "hedge": (90, 91, 92), "brick": (41, 42, 43)}
RGB = {0: (0, 0, 255), 34: (104, 80, 44), 36: (152, 132, 92), 37: (184, 160, 120), 38: (212, 188, 148), 72: (96, 44, 4), 69: (128, 68, 8), 68: (156, 96, 16), 123: (100, 40, 20), 125: (140, 76, 64), 126: (160, 100, 96),
       4: (64, 64, 64), 7: (116, 116, 116), 9: (148, 148, 148), 130: (64, 64, 100), 132: (100, 100, 136), 133: (132, 132, 164),
       200: (20, 52, 124), 202: (40, 92, 164), 203: (56, 120, 188), 178: (60, 0, 0), 179: (92, 0, 0), 180: (128, 0, 0), 1: (16, 16, 16),
       16: (52, 60, 72), 18: (88, 96, 112), 19: (108, 116, 132), 8: (132, 132, 132), 107: (88, 52, 12), 3: (48, 48, 48), 108: (136, 84, 56), 109: (164, 96, 64), 110: (184, 112, 80),
       82: (32, 80, 4), 90: (60, 88, 48), 91: (80, 104, 60), 92: (104, 124, 76), 41: (88, 4, 16), 42: (112, 16, 32), 43: (136, 32, 52)}
KEYS = ["base"] + [(m, t) for m in ("main", "alt", "roof", "glass", "wood", "metal") for t in (L, R, T)]


class Face:
    """What a wall looks like: a plain material and rectangles on it, later ones on top. None is see-through."""

    def __init__(self, mat="main", tone=None):
        self.ops = [(None, mat, tone)]

    def rect(self, u0, u1, z0, z1, mat, tone=None):
        self.ops.append(((u0, u1, z0, z1), mat, tone))
        return self

    def every(self, u0, u1, step, width, z0, z1, mat, tone=None):
        for u in np.arange(u0, u1, step):
            self.rect(u, u + width, z0, z1, mat, tone)
        return self

    def window(self, u0, u1, z0, z1, frame="alt", step=None, deep=3, bar=2):
        """A pane set back into the wall: we see its far side and its sill. `step` puts bars between the panes."""
        self.rect(u0, u1, z0, z1, "glass")
        if step:
            n = max(int(round((u1 - deep - u0) / step)), 1)
            for k in range(1, n):
                u = int(round(u0 + (u1 - deep - u0) * k / n))
                self.rect(u, u + bar, z0, z1, frame)
        self.rect(u1 - deep, u1, z0, z1, frame, "other")
        self.rect(u0, u1 - 1, z0, z0 + 2, frame, T)
        return self

    def joints(self, us, z0, z1, mat="main"):
        """Thin vertical seams between panels."""
        for u in us:
            self.rect(u, u + 1, z0, z1, mat, "other")
        return self

    def __call__(self, u, z, tone):
        out = np.full(u.shape, -1)
        for box, mat, t in self.ops:
            t = tone if t is None else 1 - tone if t == "other" and tone < 2 else t
            here = np.ones(u.shape, bool) if box is None else (u >= box[0]) & (u < box[1]) & (z >= box[2]) & (z < box[3])
            out[here] = -1 if mat is None else MATS[mat][t]
        return out


def paint(what):
    return what if callable(what) else Face(what)


class Cell:
    """One sprite of a sheet. `flip` mirrors it, with the light staying where it is."""

    def __init__(self, x, y, w=256, h=384, flip=False):
        """x, y: the front corner on the ground, in pixels of the 1x sprite."""
        self.fx, self.fy, self.w, self.h, self.flip = x * 4, y * 4, w, h, flip
        self.px, self.py = np.meshgrid(np.arange(w), np.arange(h))
        self.code = np.zeros((h, w), int)
        self.z = np.full((h, w), -1e9)
        self.mark, self.marks = 1, np.ones((h, w), int)  # which part a pixel belongs to, for region masks

    def _put(self, ok, z, code):
        ok = ok & (z >= self.z) & (code >= 0)
        self.code[ok], self.z[ok] = code[ok], np.broadcast_to(z, ok.shape)[ok]
        self.marks[ok] = self.mark

    # Screen coordinates.
    def wall(self, x0, y0, x1, y1, z0, z1, what, tone, u=None):
        """A wall above the ground line from x0, y0 to x1, y1."""
        foot = np.ceil(y0 + (self.px + .5 - x0) * (y1 - y0) / (x1 - x0))
        z = foot - 1 - self.py
        u = {None: self.px - x0, "back": x1 - 1 - self.px}.get(u, u)
        self._put((self.px >= x0) & (self.px < x1) & (z >= z0) & (z < z1), z, paint(what)(u, z, tone))

    def polygon(self, points, z, what, tone=T, slack=.3):
        """A flat surface at height z over a convex outline on the ground, clockwise."""
        x, y = self.px + .5, self.py + .5 + z
        ok = np.ones(x.shape, bool)
        for (xa, ya), (xb, yb) in zip(points, points[1:] + points[:1]):
            n = np.hypot(xb - xa, yb - ya)
            ok &= ((xb - xa) * (y - ya) - (yb - ya) * (x - xa)) / n > -slack
        self._put(ok, np.float64(z), paint(what)(x, y, tone))

    def prism(self, points, z0, z1, what, top="roof", tones=None):
        """Walls and top over a convex outline, clockwise on the screen. `what` may be a function of the wall's number."""
        for k, ((xa, ya), (xb, yb)) in enumerate(zip(points, points[1:] + points[:1])):
            if xa > xb:  # faces us
                face = what(k) if callable(what) and not isinstance(what, Face) else what
                slope = (yb - ya) / (xa - xb)
                self.wall(xb, yb, xa, ya, z0, z1, face, tones(k) if tones else L if slope < -.2 else R, "back" if slope < -.2 else None)
        if top:
            self.polygon(points, z1, top, slack=.9)

    def disc(self, x, y, r, z0, z1, what, top="roof", ramp=(-.45, None)):
        """A round thing: r is half its width on the screen. `ramp`: where the left and the top tone end and begin."""
        d = (self.px + .5 - x) / r
        foot = np.floor(y + r / 2 * np.sqrt(np.clip(1 - d ** 2, 0, 1)) + .5)
        z = foot - 1 - self.py
        a = np.arcsin(np.clip(d, -1, 1))
        face = paint(what)
        for tone, ok in ((L, d < ramp[0]), (R, d >= ramp[0]), (T, d > (2 if ramp[1] is None else ramp[1]))):
            self._put((np.abs(d) < 1) & ok & (z >= z0) & (z < z1), z, face(np.round(a * r), z, tone))
        if top:
            e = d ** 2 + ((self.py + .5 + z1 - y) / (r / 2)) ** 2
            self._put(e < 1, np.float64(z1), paint(top)(self.px, self.py, T))

    # Building coordinates.
    def at(self, p, q):
        return self.fx - p + q, self.fy - (p + q) / 2

    def box(self, p0, p1, q0, q1, z0, z1, left="main", right="same", top="same"):
        """`right` and `top` follow `left` unless given; None leaves that side out."""
        right, top = left if right == "same" else right, left if top == "same" else top
        if left is not None:
            self.wall(*self.at(p1, q0), *self.at(p0, q0), z0, z1, left, L, "back")
        if right is not None:
            self.wall(*self.at(p0, q0), *self.at(p0, q1), z0, z1, right, R)
        if top is not None:
            s, t = self.px + .5 - self.fx, 2 * (self.fy - (self.py + .5 + z1))
            p, q = (t - s) / 2, (t + s) / 2
            self._put((p >= p0 - .3) & (p < p1 + .2) & (q >= q0 - .3) & (q < q1 + .2), np.float64(z1),
                      top(np.floor(p - p0), np.floor(q - q0), T) if callable(top) else paint(top)(p, q, T))

    def vault(self, length, width, height, what):
        """A roof that is curved across q and straight along p. height(q) gives z, what(p, q, slope) the colours."""
        columns = np.arange(self.w)
        for q in width / 2 * (1 - np.cos(np.linspace(0, np.pi, 6000))):  # close steps where the arch is steep
            z = float(height(q))
            p = q - (columns + .5 - self.fx)
            row = np.floor(self.fy - (p + q) / 2 - z).astype(int)
            ok = (p >= 0) & (p < length) & (row >= 0) & (row < self.h)
            c, i = columns[ok], row[ok]
            code = what(p[ok], np.full(ok.sum(), q), height(q + .5) - height(q - .5))
            front = z >= self.z[i, c]
            self.code[i[front], c[front]], self.z[i[front], c[front]], self.marks[i[front], c[front]] = code[front], z, self.mark

    def ridged(self, p0, p1, q0, q1, height, what):
        """A roof that runs along q: height(p) gives z, what(p, q) the colours."""
        columns = np.arange(self.w)
        for p in np.arange(p0, p1, .05):
            z = float(height(p))
            q = p + (columns + .5 - self.fx)
            row = np.floor(self.fy - (p + q) / 2 - z).astype(int)
            ok = (q >= q0) & (q < q1) & (row >= 0) & (row < self.h)
            c, i = columns[ok], row[ok]
            front = z >= self.z[i, c]
            self.code[i[front], c[front]], self.z[i[front], c[front]] = what(p, q[ok])[front], z
            self.marks[i[front], c[front]] = self.mark

    def rim(self, p0, p1, q0, q1, z0, z1, w=4, mat="main"):
        """A parapet: four thin walls, so the inside of the far ones shows."""
        self.box(p1 - w, p1, q0, q1, z0, z1, mat)
        self.box(p0, p1, q1 - w, q1, z0, z1, mat)
        self.box(p0, p1, q0, q0 + w, z0, z1, mat)
        self.box(p0, p0 + w, q0, q1, z0, z1, mat)

    def railing(self, p0, q0, p1, q1, z, h=9, step=8, mat="metal"):
        """Posts and two rails along p or along q."""
        n = abs(p1 - p0) + abs(q1 - q0)
        f = Face(None).rect(0, n, z + h // 2, z + h // 2 + 1, mat).rect(0, n, z + h - 1, z + h, mat, T).every(0, n, step, 2, z, z + h, mat).rect(n - 2, n, z, z + h, mat)
        if p0 == p1:
            self.wall(*self.at(p0, min(q0, q1)), *self.at(p0, max(q0, q1)), z, z + h, f, R)
        else:
            self.wall(*self.at(max(p0, p1), q0), *self.at(min(p0, p1), q0), z, z + h, f, L, "back")

    def pole(self, p, q, z0, z1, w=2, mat="metal"):
        self.box(p, p + w, q, q + w, z0, z1, mat)

    def line(self, points, mat="metal", tone=R, w=1):
        """Thin line on the picture between points (x, y, z on the ground plane and up), for cables and struts."""
        for (xa, ya, za), (xb, yb, zb) in zip(points, points[1:]):
            n = int(max(abs(xb - xa), abs(yb - za - ya + zb + za - zb), abs((yb - zb) - (ya - za)), 1)) * 2
            for t in np.linspace(0, 1, n + 1):
                x, y, z = xa + (xb - xa) * t, ya + (yb - ya) * t, za + (zb - za) * t
                for k in range(w):
                    i, j = int(np.floor(y - z)), int(np.floor(x)) + k
                    if 0 <= i < self.h and 0 <= j < self.w and z >= self.z[i, j]:
                        self.code[i, j], self.z[i, j], self.marks[i, j] = MATS[mat][tone], z, self.mark

    def result(self):
        code = self.code
        if self.flip:
            swap = {a: b for m in MATS.values() for a, b in ((m[0], m[1]), (m[1], m[0]))}
            code = np.vectorize(lambda c: swap.get(c, c))(code[:, ::-1])
        return code


def rgb(code):
    out = np.zeros(code.shape + (3,), np.uint8)
    for k, c in RGB.items():
        out[code == k] = c
    return out


def sheet(source, cells, swap=False):
    """A 4x sheet with the layout and the colour table of the 1x sheet. cells: {(x, y) of a cell's corner at 1x: Cell}.
    `swap` exchanges the colours of "main" and "alt": only "main" is free of upstream's brick texture, so wood needs it."""
    small = np.asarray(Image.open(source).convert("RGB"))
    blue = np.zeros_like(small)
    blue[:] = RGB[0]
    frame = (small >= 252).all(2)
    blue[frame] = 255
    # The first row holds the colours, so whole columns there would look like a frame.
    blue[0] = small[0]
    if swap:
        for x in np.where(~frame[2] & frame[2][np.r_[0, :len(frame[2]) - 1]])[0]:
            blue[0, x + 1:x + 4], blue[0, x + 4:x + 7] = small[0, x + 4:x + 7], small[0, x + 1:x + 4]
    out = np.kron(blue, np.ones((4, 4, 1), np.uint8))
    # The templates read three rows more than a cell has: they must not be white, not even under an empty cell.
    for y in np.flatnonzero((blue == 255).all(2).mean(1) > .5):
        if y > 1:
            out[y * 4:y * 4 + 3] = out[y * 4 - 1]
    for (x, y), cell in cells.items():
        out[y * 4 + cell.h:(y * 4 + cell.h) // 4 * 4 + 3, x * 4:x * 4 + cell.w] = RGB[0]
        out[y * 4:y * 4 + cell.h, x * 4:x * 4 + cell.w] = rgb(cell.result())
    return Image.fromarray(out)
