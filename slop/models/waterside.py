"""Docks, canal locks and the rail waypoint. Units are pixels of the 1x sprite. "main" is concrete here (colours swapped)."""
import numpy as np

import depots
from housekit import L, MATS, R, T, Wall, px
from shapekit import RGB, Face
from workskit import Works, blur

# Colours of the foam at the foot of a wall, and of the navigation lights (these blink, so their values are fixed).
WATER = {410: (68, 96, 140), 411: (72, 100, 144), 412: (100, 132, 168), 413: (216, 244, 252)}
LIGHTS = {414: (48, 48, 0), 415: (64, 64, 0), 416: (80, 80, 0)}
depots.PAINT.update(WATER | LIGHTS)
RGB.update(WATER | LIGHTS)
WAVE = np.random.default_rng(2727)


def piling(top, low=None, band=1.):
    """Sheet piling under a concrete beam. top: height, low(p): lower edge."""
    def f(u, z, tone):
        m = MATS["main"]
        k = np.floor(u + 1e-6).astype(int) % 8
        light, dark, black = m[tone], m[L], MATS["base"][0]
        row = [light, light, light, dark, black, black, black, dark] if tone == R else [m[R], light, light, light, black, black, black, black]
        out = np.array(row)[k]
        z4 = z / 4
        out = np.where(z4 >= top - band, m[tone], out)
        out = np.where((z4 >= top - band - .25) & (z4 < top - band), black, out)
        out = np.where(z4 >= top - .25, m[T], out)
        if low:
            out = np.where((z + .5) / 4 < low((u + .5) / 4), -1, out)
        return out
    return f


def chamber(top, low=None):
    """The side of the lock towards the ships: ribs, and an iron rail that ships rub against."""
    f = Wall("main").e(.25, 32, 4, 1, 0, 99, "main", "other").e(0, 32, 4, .25, 0, 99, "base")
    f.r(0, 99, top - 2.25, top - 1.25, "metal", L).r(0, 99, top - 1.5, top - 1.25, "metal").r(0, 99, top - 2.5, top - 2.25, "base")
    f.r(0, 99, top - .75, top, "main", "other").r(0, 99, top - .25, top, "main", T)

    def g(u, z, tone):
        out = np.array(f(u, z, tone))
        if low:
            out[(z + .5) / 4 < low((u + .5) / 4)] = -1
        return out
    return g


def rail(c, a, b, z, h=3.25, first=0.):
    """Posts every 4 pixels, a thick upper and a thin lower rail, from a to b (p, q)."""
    n = abs(b[0] - a[0]) + abs(b[1] - a[1])
    f = Wall(None).r(0, n, h - .5, h, "metal").r(0, n, h - .25, h, "metal", T).r(0, n, h * .5, h * .5 + .25, "metal")
    for u in [*np.arange(first, n - .4, 4), n - .5]:
        f.r(u, u + .5, 0, h, "metal").r(u + .25, u + .5, 0, h, "metal", L)

    def shifted(u, v, tone):
        return f(u, v - px(z), tone)
    if a[1] == b[1]:
        c.wall(*c.at(px(max(a[0], b[0])), px(a[1])), *c.at(px(min(a[0], b[0])), px(a[1])), px(z), px(z + h), shifted, L, "back")
    else:
        c.wall(*c.at(px(a[0]), px(min(a[1], b[1]))), *c.at(px(a[0]), px(max(a[1], b[1]))), px(z), px(z + h), shifted, R)


def lamp(c, p, q, z, post=6.5):
    """A navigation light: white roof, three dark yellow windows that blink one after the other."""
    c.layer()
    if post > 1:
        c.round(p, q, 1.9, z, z + .75, "roof", ramp=(-.3, .3)).round(p, q, 1.2, z + .5, z + post, "base").round(p, q, 1.2, z + .5, z + post, _side, None, ramp=(-.2, None))
    else:
        c.round(p, q, 1.9, z, z + post, "roof", ramp=(-.3, .3))
    z += post
    c.turned(p, q, [(z, 1.4), (z + 1, 2.4), (z + 1.75, 3)], "metal", ramp=(-.35, .5))

    def window(a, zz, tone):
        out = np.full(a.shape, MATS["metal"][tone])
        k = np.where(a < -25, 0, np.where(a < 25, 1, 2))
        near = np.abs(a - np.array([-52, 0, 52])[k]) < np.array([17, 11, 17])[k]
        return np.where(near & (np.abs(a) < 90), 414 + k, out)
    c.turned(p, q, [(z + 1.75, 3), (z + 4.9, 3)], window, ramp=(-.45, .55), degrees=True)
    c.turned(p, q, [(z + 4.75, 3.6), (z + 5.25, 3.6), (z + 6.25, 2.4), (z + 6.5, 1.2)], "metal", ramp=(-.6, -.1))
    c.round(p, q, .5, z + 6.5, z + 7.25, "metal", ramp=(-.2, .2))


def _side(u, z, tone):
    return np.where(tone == R, np.full(u.shape, MATS["main"][L]), -1)


def foam(c, points, white, deep=3.):
    """Water that laps at the foot of a wall through the given points (p, q), from left to right on the picture: dark next to
    the wall, a white crest from white[0] to white[1] (shares of the whole width)."""
    pts = [c.at(px(p), px(q)) for p, q in points]
    xs, ys = np.array(pts).T
    x = c.px + .5
    foot = np.interp(x, xs, ys)
    s = (x - xs[0]) / (xs[-1] - xs[0])
    room = np.clip(c.h - foot + .5, 6, deep * 4 + 2) / (deep * 4 + 2)  # squeezed where the sprite ends
    d = (c.py + .5 - foot) / room
    w = 1.1 * np.sin(x * .19 + 1) + .9 * np.sin(x * .083 + 2)
    n = deep * 4 * np.clip(np.minimum(s, 1 - s) * 14 + .35, 0, 1)
    out = np.where(d < 3.5 + w * .5, 410, np.where(d < 6.5 + w, 411, 412))
    crest = (np.abs(d - (8.2 + w)) < 1.4 * np.clip(np.minimum(s - white[0], white[1] - s) * 12, 0, 1) / room) & (s > white[0]) & (s < white[1])
    out = np.where(crest, 413, out)
    gap = (d > n - 2.5) & (np.sin(x * .31) > .55) & ~crest  # a broken outer edge
    ok = (s >= 0) & (s < 1) & (d > -1) & (d < n + w * .5) & ~gap & (c.code == 0)
    c.code[ok] = out[ok]


def slabs(q0, q1, n=32, step=8, start=0.):
    """A paved walk: joints across it, darker along its edges."""
    f = Face("roof")
    for p in np.arange(start + step, n, step):
        f.rect(px(p), px(p) + 1, 0, 999, "roof", L)
    return f.rect(0, 9999, 0, 1, "roof", R).rect(0, 9999, px(q1 - q0) - 1, px(q1 - q0), "roof", R)


def wall(kind, top, low=None, end=None, light=False, water=False):
    """One side of a lock. kind: "near" or "far" side as seen by us; end: where a rail closes the walk."""
    def make(sea):
        c = Works(0, 32 if kind == "near" else 58, 64 if kind == "near" else 51, 64)
        c.skin = None
        side = (piling if kind == "near" else chamber)(top, low)
        head = Wall("main").r(0, 99, top - .25, top, "main", T).r(0, 99, top - 1.25, top - 1, "main", L).r(2.75, 3, 0, top - 1.25, "main", L)

        def front(u, z, tone):
            out = np.array(head(u, z, tone))
            if low:
                out[(z + .5) / 4 < low(0)] = -1
            return out
        c.b(0, 32, 0, 6, 0, top, side, front, None)
        c.b(0, 32, 0, 1, top, top, None, None, Face("main").every(px(8), px(32), px(8), 1, 0, 9, "main", R))
        c.b(0, 32, 1, 5, top, top, None, None, slabs(1, 5))
        c.b(0, 32, 5, 6, top, top + 1, Wall("main").r(0, 99, top, top + .25, "base"), "main", "main")
        for p in (8, 16, 24):
            c.b(p, p + .25, 5, 6, top, top + 1, None, None, Face("main", R))
        if kind == "near":
            q, z, first = .25, top, .5
        else:
            q, z, first = 5.75, top + 1, 1.5
        sign = Wall("wood").r(0, 2.75, top + .75, top + 1, "wood", L).r(0, 2.75, z + 2.25, z + 2.5, "wood", T)
        s0 = 12.75 if kind == "near" else 8.75
        far = end == "far"
        if far:
            rail(c, (31.5, .25), (31.5, 5.75), top, first=0)
        rail(c, (0, q), (32 if kind == "near" else 26, q) if not (kind == "far" and far) else (31.5, q), z, first=first)
        c.b(s0, s0 + 2.75, q - .1, q + .15, z + .75, z + 2.5, sign, "wood", "wood")
        if end == "near":
            rail(c, (.25, .25), (.25, 5.75), top, first=0)
        if sea and light:
            lamp(c, 1.25 if end == "near" else 29.75, 3, top)
            if end == "near":  # the post stands behind the rail
                c.layer()
                rail(c, (.25, .25), (.25, 5.75), top, first=0)
                if kind == "near":
                    rail(c, (0, q), (8, q), z, first=first)
            elif kind == "near":
                c.layer()
                rail(c, (24, q), (32, q), z, first=2.5)
        if sea and water:
            ends = [(0, 0), (0, 8)] if end == "near" else [(0, 0)]
            foam(c, [(32, 0), *ends] if kind == "near" else ends, (.3, .8) if kind == "near" else (2, 3), 3 if kind == "near" else 2.25)
        return c
    return make


def road(c, q0, q1, top, n=32, seed=0):
    """Worn tarmac, lighter in the middle, as upstream's 1x has it."""
    rng = np.random.default_rng(1309 + seed)
    u, v = c.px + .5 - c.fx, 2 * (c.fy - c.py - .5 - top * 4)
    p, q = (v - u) / 8, (v + u) / 8
    ok = np.isin(c.code, MATS["alt"]) & (np.abs(c.z - top * 4) < 1) & (q > q0 - .5) & (q < q1 + .5) & (p >= -1) & (p <= n + 1)

    def clumps(radius, spread):
        a = blur(rng.integers(0, 256, c.code.shape), radius) - 127.5
        return a * spread / a.std()
    s = (q - q0) / (q1 - q0)
    g = 52 + 50 * np.clip(np.sin(np.pi * np.clip(s, 0, 1)) * 1.15, 0, 1) + 7 * np.exp(-((s - .33) / .05) ** 2) + 7 * np.exp(-((s - .67) / .05) ** 2)
    g = g + rng.normal(0, 3, c.code.shape) + clumps(.9, 4) + clumps(5, 3)
    c.over[ok] = np.stack([np.clip(g, 32, 130)] * 3 + [np.full(g.shape, 255)], 2)[ok].astype(np.uint8)


def dock(kind):
    """kind: "pier" in the water, "down" and "up" on a slope whose foot is near or far."""
    def make(sea):
        c = Works(0, 36, 62, 64)
        c.skin = None
        top = 9
        low = {"pier": None, "down": lambda p: p / 4, "up": lambda p: 8 - p / 4}[kind]
        front = piling(top) if kind == "pier" else Wall("main").r(0, 99, top - .25, top, "main", T).r(0, 99, top - 1.25, top - 1, "main", L).e(8, 24, 8, .25, 0, top - 1.25, "main", L)
        if kind == "up":
            front = Wall(None).r(0, 99, 8, 9, "main").r(0, 99, 8.75, 9, "main", T)
        c.b(0, 32, 0, 24, 0, top, piling(top, low), front, None)
        kerb = Face("main").every(px(8), px(32), px(8), 1, 0, 99, "main", R)
        c.b(0, 32, 0, 1.25, top, top, None, None, kerb).b(0, 32, 22.75, 24, top, top, None, None, kerb)
        c.b(0, 32, 1.25, 3, top, top, None, None, slabs(1.25, 3)).b(0, 32, 21, 22.75, top, top, None, None, slabs(21, 22.75))
        c.b(0, 32, 3, 21, top, top, None, None, "alt")
        road(c, 3, 21, top)
        spots = {"pier": (4, 12, 20, 28), "down": (4,), "up": (28,)}[kind]
        for q in (22.9, .9):
            for p in spots:
                c.round(p, q, 1.5, top, top + .25, "base")
                c.turned(p, q, [(top + .25, 1.2), (top + 1.5, 1), (top + 1.75, 1.6), (top + 2.5, 1.6), (top + 2.75, 1.1)], "main", ramp=(-.25, .55))
        if kind != "pier":
            a, b = (8, 29.25) if kind == "down" else (3, 24.25)
            for q in (23.75, .25):
                rail(c, (a, q), (b, q), top, first=.5)
                for p in ((a + 5, a + 13)):
                    sign = Wall("wood").r(0, 2.5, top + .75, top + 1, "wood", L).r(0, 2.5, top + 2.25, top + 2.5, "wood", T)
                    c.b(p, p + 2.5, q - .1, q + .15, top + .75, top + 2.5, sign, "wood", "wood")
        elif sea:
            lamp(c, 29.75, 1.6, top, .75)
            lamp(c, 1.6, 21.6, top, .75)
            foam(c, [(32, 0), (0, 0), (0, 25)], (.2, .9))
        return c
    return make


def up(p):
    return p / 4


def down(p):
    return 8 - p / 4


LOCKS = {(1, 0): dock("pier"), (0, 0): dock("down"), (0, 2): dock("up"),
         (2, 0): wall("near", 3, end="far"), (2, 2): wall("near", 3, end="near"),
         (3, 0): wall("far", 3, end="far"), (3, 2): wall("far", 3, end="near"),
         (4, 0): wall("near", 11, up), (4, 2): wall("near", 11, down), (5, 0): wall("far", 11, up), (5, 2): wall("far", 11, down),
         (6, 0): wall("near", 11, end="near", light=True, water=True), (6, 2): wall("near", 11, end="far", light=True, water=True),
         (7, 0): wall("far", 11, end="near", light=True, water=True), (7, 2): wall("far", 11, end="far", light=True)}


def cells(name):
    out = {}
    for (x, y), make in LOCKS.items():
        for flip in (0, 1):
            out[1 + 65 * x, 1 + 65 * (y + flip)] = make(name.endswith("sealevel")), flip
    return out
