"""Depots for ships, trams, monorails and maglevs, and the rail waypoint. Units are pixels of the 1x sprite.

Every depot is drawn for one direction, as seen from its open end and from behind; the other direction is its mirror image.
Sheets marked SWAP have the colours of "main" and "alt" exchanged, because "alt" gets upstream's bricks: there "main" is concrete.
What a train hides or is hidden by goes to region 2 (`c.mark = 2`): the inner side of the far wall.
"""
import numpy as np

from housekit import L, MATS, R, T, House, Wall, px
from shapekit import RGB, Face
from housekit import chance
from workskit import Works, slope

# Colours that upstream paints on top of a finished sprite. They leave through *_overlaynormal.png.
PAINT = {400: (252, 208, 0), 401: (16, 16, 16), 402: (252, 184, 0)}
RGB.update(PAINT)
MATS.update({"yellow": (400, 400, 400), "black": (401, 401, 401)})


def cut(face, high, low=None):
    """A wall between two outlines, given as [(u, z), ...]."""
    us, hs = zip(*high)
    ls = low and list(zip(*low))

    def f(u, z, tone):
        v = (u + .5) / 4
        out = np.array(face(u, z, tone))
        out[z / 4 >= np.interp(v, us, hs)] = -1
        if ls:
            out[z / 4 < np.interp(v, *ls)] = -1
        return out
    return f


def arch(f, u0, u1, z0, z1, mat, tone=None, step=.25):
    """A rectangle with a round top."""
    r, m = (u1 - u0) / 2, (u0 + u1) / 2
    f.r(u0, u1, z0, z1 - r, mat, tone)
    for z in np.arange(z1 - r, z1, step):
        w = np.sqrt(max(r * r - (z + step / 2 - z1 + r) ** 2, 0))
        f.r(m - w, m + w, z, z + step, mat, tone)
    return f


def warning(f, box, along):
    """Black and yellow stripes. box: u0, u1, z0, z1. along: the direction that the band runs in, "u" or "z"."""
    u0, u1, z0, z1 = map(px, box)

    def g(u, z, tone):
        out = np.array(f(u, z, tone))
        here = (u >= u0) & (u < u1) & (z >= z0) & (z < z1) & (out >= 0)
        slant = np.floor((u + z) / 7).astype(int) % 2 if along == "z" else np.floor((u - z) / 7).astype(int) % 2
        out[here] = np.where(slant[here], 400, 401)
        return out
    return g


# --- ships ---
def lanterns(c, p0, p1):
    """Two long roof lights side by side, ridges along p, in light frames. The slope that falls away from us is seen almost
    edge-on, so it only gets marks that change along p."""
    m, g = MATS["metal"], MATS["glass"]

    def height(p, q):
        return 17 + slope((q % 16) / 16) * 4

    def cover(p, q):
        s = (q % 16) / 16
        t, k = np.minimum(s, 1 - s) * 2, (p - p0) % ((p1 - p0) / 2)
        out = np.where(s < .5, g[L], g[R])
        bar = (k < .75) | (p > p1 - .5)
        out = np.where(bar, np.where(k < .25, m[L], m[T]), out)
        fine = (np.abs(k - (p1 - p0) / 4) < .13) & (s < .5)
        out = np.where(fine, m[L], out)
        near = s < .5
        out = np.where(near & (t < .1), m[R], np.where(near & (t > .8), m[R], out))
        out = np.where(t > .9, m[T], out)
        return np.where((p < p0 + .5), m[T], out)

    c.surface(p0, p1, 0, 32, height, cover, fine=.08, tint=lambda p, q: np.full(p.shape, 128))
    c.mixed = True


def lantern_end(face):
    """The wall under the end of the roof lights, with a frame along its upper edge."""
    def f(u, z, tone):
        v, z4 = (u + .5) / 4, (z + .5) / 4
        top = 17 + slope((v % 16) / 16) * 4 + .3
        out = np.array(face(u, z, tone))
        on = (z4 > top - 1) & (out >= 0)
        out[on] = MATS["metal"][tone]
        out[on & (z4 > top - .5)] = MATS["metal"][T]
        out[(z4 > top - 1.25) & (z4 <= top - 1) & (out >= 0)] = MATS["base"][0]
        out[z4 > top] = -1
        return out
    return f


def concrete(joints=8., n=32, mat="main"):
    """Cast concrete: joints of the formwork, and the holes of its ties."""
    f = Wall(mat).e(joints, n - 1, joints, .25, 0, 99, mat, "other").r(0, 99, 8.25, 8.5, mat, "other")
    for u in np.arange(joints / 2, n, joints):
        for z in (4.25, 12.25):
            for d in (-2, 2):
                f.r(u + d, u + d + .25, z, z + .25, "base")
    return f


def ship(front):
    def make():
        c = Works(0, 32, 64, 64)
        c.skin = None
        side = concrete()

        def panel(p0):
            u = p0
            side.r(u, u + 4, 3.5, 14, "wood").r(u + 4, u + 4.25, 3.5, 14.25, "main", "other").r(u, u + 4, 14, 14.25, "base")
            side.r(u + 1.9, u + 2.15, 3.5, 14, "wood", "other").r(u, u + 4, 8.5, 8.75, "wood", "other")
            side.r(u - .25, u + 4.25, 3, 3.5, "main", T).r(u - .25, u + 4.25, 2.75, 3, "base")
        for p in (2,) if front else (14, 20, 26):
            panel(p)
        side.r(0, 99, 16, 16.25, "base")
        # The far wall: its inner side is what stands behind a ship.
        c.mark = 2 if front else 1
        c.b(0, 32, 31, 32, 0, 16, concrete(), None, None)
        c.mark = 1
        c.b(0, 32, 31, 32, 16, 17, "main")
        face = Wall("main").r(0, 32, 11.5, 11.75, "main", L).r(0, 32, 11.75, 12, "main", T)
        for u in (8, 16, 24):
            face.r(u, u + .25, 12, 99, "main", L)
        ends = Wall("main").r(.75, 1, 0, 12, "main", L).r(31, 31.25, 0, 12, "main", L)

        def gate(u, z, tone):
            open_ = (u >= 4) & (u < 124) & (z < 46)
            out = np.where((z >= 46), face(u, z, tone), ends(u, z, tone))
            return np.where(open_, -1, out)
        c.b(0, 32, 0, 1, 0, 17, side, None, "main")
        flat = (12, 32) if front else (0, 20)
        c.b(*flat, 1, 31, 15, 16, None, None, "roof")
        c.felt(*flat, 1, 31, 16, "q", 5)
        if front:
            c.b(0, .5, 0, 32, 0, 22, None, lantern_end(gate), None)
            lanterns(c, 0, 12)
        else:
            c.b(0, .5, 0, 32, 0, 16.25, None, gate, "roof")
            c.b(20, 20.5, 0, 32, 16, 22, None, lantern_end(Wall("main").e(8, 32, 8, .25, 0, 99, "main", L).r(0, 99, 16, 16.5, "base")), None)
            lanterns(c, 20, 32)
        for p0, p1 in ((16, 23), (25.5, 32)) if front else ((0, 3), (6, 13)):
            for q in (3.5, 19.5):
                n, m = px(p1 - p0), px(8)
                top = Face("glass").rect(0, n, 0, 2, "metal", T).rect(0, n, m - 2, m, "metal", T).rect(0, n, m // 2 - 1, m // 2, "metal", T)
                if p0:
                    top.rect(0, 2, 0, m, "metal", T)
                if p1 < 32:
                    top.rect(n - 2, n, 0, m, "metal", T)
                c.b(p0, p1, q, q + 8, 16, 17, "metal", "same", top)
        return c
    return make


# --- trams ---
TRAM_ROOF = [(-9, 17), (0, 17), (6, 21), (22, 21), (28, 17), (99, 17)]


def tram(front):
    def make():
        c = Works(0, 34, 63, 64)
        c.skin = None
        side = Wall("alt").r(0, 99, 0, .75, "alt", "other").r(0, 99, .5, .75, "alt", T)
        for u in np.arange(0, 32, 8):
            side.r(u + .75, u + 2, 0, 10.5, "alt", "other").r(u + .75, u + 2, 10.25, 10.5, "alt", T).r(u + .5, u + .75, 0, 10.5, "base")
            arch(side, u + 2.75, u + 7.75, 2.5, 11, "alt", "other")
            arch(side, u + 3, u + 7, 3, 10.75, "glass")
            side.r(u + 4.9, u + 5.15, 3, 10.5, "metal", L).r(u + 3, u + 7, 5.5, 5.75, "metal", L).r(u + 3, u + 7, 8.25, 8.5, "metal", L)
            side.r(u + 2.5, u + 7.75, 2.25, 3, "alt", T).r(u + 2.5, u + 7.75, 2, 2.25, "base")
        if front:
            c.mark = 2
            c.b(0, 32, 27, 28, 0, 17, Wall("alt").e(3, 32, 8, 1, 0, 99, "alt", "other"), None, None)
            c.mark = 1
            c.b(0, 1, 0, 1, 0, 14, None, "alt", None).b(0, 1, 27, 28, 0, 14, None, "alt", None)
        else:
            back = Wall("alt").r(0, 99, 0, .75, "alt", L).r(0, 99, .5, .75, "alt", T)
            for u in (0, 9, 18, 27):
                back.r(u, u + 1, 0, 14, "alt", T).r(u + 1, u + 1.25, 0, 14, "alt", L)
            arch(back, 11, 17, .75, 10, "alt", L)
            c.b(0, 1, 0, 28, 0, 15, None, back, None)
        c.b(0, 32, 0, 1, 0, 13, side, None, None)

        # Valances: blue boards in a grey frame.
        def boards(lo, hi, n):
            f = Wall("metal")
            f.e(.5, n, 2, 1, lo + .75, hi, "wood").e(.25, n, 2, .25, lo + .5, hi, "metal", L).e(1.5, n, 2, .25, lo + .5, hi, "metal", T)
            return f
        c.b(-.5, 32, -.5, 0, 12, 17, boards(12, 16, 32).r(0, 99, 12, 12.25, "metal", T).r(0, 99, 16.25, 17, "metal").r(0, 99, 16.75, 17, "metal", T), None, None)
        roof = [(u, z) for u, z in TRAM_ROOF]
        low = [(-1, 12), (4, 12), (5, 15), (10.5, 15), (11.5, 12), (16, 12), (17, 15), (22.5, 15), (23.5, 12), (30, 12)]
        base = boards(0, 99, 28)

        def valance(u, z, tone):
            v = (u + .5) / 4 - .5
            out, top, bottom = np.array(base(u, z, tone)), np.interp(v, *zip(*roof)), np.interp(v, *zip(*low))
            out[(z / 4 < bottom + .75) | (z / 4 > top - 1.25)] = MATS["metal"][tone]
            out[(z / 4 < bottom + .25)] = MATS["metal"][L]
            return out
        c.b(-.5, 0, -.5, 28, 0, 22, None, cut(valance, roof, low), None)

        def height(p, q):
            return np.interp(q, *zip(*TRAM_ROOF))

        def cover(p, q):
            m, g = MATS["roof"], MATS["metal"]
            near, far = q < 6, q > 22
            out = np.where(near, m[L], np.where(far, m[R], m[T]))
            k = (p + .5) % 6.4
            slope = near | far
            out = np.where(slope & (k < 1), np.where(k < .25, g[R], np.where(k < .75, g[T], g[L])), out)
            j = p % 4
            out = np.where(~slope & (j < .25), m[L], np.where(~slope & (j < .5), m[R], out))
            for e in (6, 22):
                d = q - e
                out = np.where((d > -.5) & (d < .5), np.where(d < 0, g[T], g[R]), out)
            out = np.where((q < 0) | (q > 27.75) | (p < 0), g[T], out)
            return np.where(p > 31.5, g[R], out)
        c.surface(-.5, 32, -.5, 28, height, cover)

        # The transformer on the roof.
        d = 2.75 if front else 14.5
        c.layer()
        spots = [(d + 10.2, 16.5), (d, 16.5), (d + 10.2, 8.2), (d, 8.2)]

        def post(p, q):
            c.round(p, q, 1.9, 21, 21.75, "metal", ramp=(-.3, .3))
            for k in range(4):
                z = 21.75 + 1.85 * k
                c.round(p, q, 1.15, z, z + 1.85, "metal", ramp=(-.1, .7)).round(p, q, 1.85, z + .6, z + 1.35, "wood", ramp=(-.35, .8))
            c.turned(p, q, [(29.1, 1.1), (30, 2.4), (31.2, 2.75), (32.4, 2.4), (33.3, 1.2)], "metal", ramp=(-.3, .3))
            c.round(p, q, .5, 33.2, 35.8, "soot")

        def bar(q):
            c.pipe([(d - .3, q, 36), (d + 10.6, q, 36)], .45, split=.1)
        for p, q in spots[:2]:
            post(p, q)
        bar(16.5)
        c.layer()
        a, b = d + 2.8, 9.75
        for p, q in ((a + 4.25, b + 4.25), (a + 4.25, b + .25), (a + .25, b + 4.25), (a + .25, b + .25)):
            c.b(p, p + .5, q, q + .5, 21, 25.5, "metal")
        box = Wall("main").e(.75, 4.5, .75, .25, 26.25, 30, "main", "other").r(0, 5, 25.5, 26, "main", L).r(0, 5, 30.25, 30.5, "main", T)
        c.b(a, a + 5, b, b + 5, 25.5, 30.5, box, "same", Face("main").rect(2, 18, 2, 3, "main", R).rect(2, 18, 17, 18, "main", R).rect(8, 12, 8, 12, "main", L))
        c.layer()
        for p, q in spots[2:]:
            post(p, q)
        bar(8.2)
        return c
    return make


# --- monorails ---
def gate(face, n, wide, high, posts):
    """An opening in the wall `face` with a warning band round it. n: width of the wall, wide: of the pillars, high: of the opening."""
    a, b = wide, n - wide

    def pillars(u, z, tone):
        out = np.array(face(u, z, tone))
        out[(u / 4 >= a) & (u / 4 < b) & (z / 4 < high)] = -1
        return out
    w = 2
    f = warning(pillars, (a - w, a, 0, high), "z")
    f = warning(f, (b, b + w, 0, high), "z")
    return warning(f, (a - w, b + w, high, high + w), "u")


def far_post(c, W, wide=4, high=9):
    """The post at the far side of the gate stands behind the train, like the inside of the hall."""
    u = c.px + .5 - c.fx
    z = (2 * (c.fy - c.py - .5) - u) / 8
    c.marks[(c.code > 0) & (u >= (W - wide) * 4) & (z < high)] = 2


def oval(f, u, z):
    """The tall round window: 4 by 7 with its frame, a light sill."""
    arch(f, u - .25, u + 4.25, z - .5, z + 7.25, "main", "other")
    rows = [(0, 1.25), (.25, .75), (.5, .5), (.75, .25)]

    def shape(u0, u1, z0, z1, mat, tone=None):
        for d, s in rows:
            f.r(u0 + s, u1 - s, z0 + d, z0 + d + .25, mat, tone).r(u0 + s, u1 - s, z1 - d - .25, z1 - d, mat, tone)
        f.r(u0, u1, z0 + 1, z1 - 1, mat, tone)
    shape(u, u + 4, z, z + 7, "metal")
    shape(u + .75, u + 3.25, z + .75, z + 6.25, "glass")
    f.r(u + .75, u + 3.25, z + 3.25, z + 3.5, "metal", "other")
    f.r(u - .25, u + 4.25, z - 1, z - .25, "main", T).r(u - .25, u + 4.25, z - 1.25, z - 1, "base")
    return f


def monorail(front):
    N, W, tooth = 26, 24, 6.5

    def make():
        c = Works(0, 34 if front else 32, 61 if front else 60, 64)
        c.skin = None
        side = Wall("main").r(0, 99, 0, .75, "main", "other").r(0, 99, 10.5, 11.25, "roof", L)
        for u in (0, 8, 16, 24):
            side.r(u + .75, u + 1.75, 0, 9.5, "main", "other").r(u + .5, u + .75, 0, 9.5, "base").r(u + .75, u + 1.75, 9.25, 9.5, "main", T)
        for u in (3, 11, 19):
            oval(side, u, 2.25)
        side.r(0, 99, 11.25, 13, "wood").r(0, 99, 11.25, 11.5, "base").r(0, 99, 12.5, 13, "wood", "other")
        wall = Wall("main").r(0, 99, 0, .75, "main", L).r(0, 99, 11.25, 13, "wood").r(0, 99, 11, 11.25, "main", L).r(0, 99, 12.5, 13, "wood", T)
        if front:
            c.mark = 2
            c.b(0, N, W - 1, W, 0, 13, Wall("main").e(3, N, 6, 1, 0, 99, "main", "other"), None, None)
            c.mark = 1
            wall.r(3.5, 3.75, 0, 11, "main", L)
            c.b(0, .5, 0, W, 0, 13, None, gate(wall, W, 4, 9, None), None)
        else:
            for u in (6, 12, 18):
                wall.r(u, u + .25, .75, 11, "main", L).r(u + .25, u + .5, .75, 11, "main", T)
            c.b(0, .5, 0, W, 0, 13, None, wall, None)
        c.b(0, N, 0, 1, 0, 13, side, None, None)

        def rise(p):
            s = (p % tooth) / tooth
            return 13 + 3.5 * (s if front else 1 - s)

        def height(p, q):
            return rise(p)

        def cover(p, q):
            m, b = MATS["roof"], MATS["wood"]
            s = p % tooth
            out = np.full(p.shape, m[T])
            k = q % 6
            bar = (k < .5) | (q > W - .5)
            if front:
                out = np.where(s < 1, m[L], np.where(s < 1.5, m[R], out))
                out = np.where(bar, np.where(k < .25, b[T], b[R]), out)
                out = np.where(s > tooth - .75, b[T], out)
                return np.where(s < .3, b[L], out)
            out = np.where(bar, b[T], out)
            return np.where(s < .75, b[T], out)
        
        def light(p, q):  # every pane shines a little differently
            return 12 + (chance(np.floor(p / tooth), np.floor(q / 6), 11 + front) * 6).astype(int) * 34

        c.surface(0, N, 0, W, height, cover, fine=.08, tint=light)
        c.mixed = True
        for k in range(4):
            p = k * tooth
            if not front:  # upright glass towards us
                f = Wall("roof").e(0, W, 6, .5, 0, 99, "wood").e(.5, W, 6, .25, 0, 99, "roof", L).r(0, W, 16, 16.5, "wood", T).r(0, W, 13, 13.25, "wood", L).r(W - .25, W, 0, 99, "wood", L)
                c.b(p, p + .1, 0, W, 13, 16.5, None, f, None)

        def end(u, z, tone):  # the triangles at the side
            v = N - (u + .5) / 4 if tone == R else (u + .5) / 4
            z = (z + .5) / 4
            top = np.array([rise(x) for x in np.ravel(v)]).reshape(v.shape)
            out = np.full(v.shape, MATS["roof"][L])
            s = v % tooth
            out[(top - z < 1) | (np.minimum(s, tooth - s) < .6) | (z < 13.6)] = MATS["wood"][L]
            out[top - z < .2] = MATS["wood"][T]
            out[z > top + .3] = -1
            return out
        c.b(0, N, 0, .1, 13, 17, end, None, None)
        if front:
            far_post(c, W)
        return c
    return make


# --- maglevs ---
def maglev(front):
    N, W = 26, 24

    def make():
        c = Works(0, 34 if front else 32, 61 if front else 60, 64)
        c.skin = None

        def slats(z0, z1, n, f, mat="wood"):
            return f.r(0, n, z0, z1, mat, "other").e(.25, n, 1, .5, z0, z1, mat).e(0, n, 1, .25, z0, z1, mat, L)
        side = Wall("main").r(0, 99, 0, .75, "main", "other").e(6.5, 25, 6.5, .25, 0, 9, "main", "other")
        side.r(1, 25, 1.75, 2.5, "main", T).r(1, 25, 1.5, 1.75, "base").r(1, 25, 2.5, 2.75, "main", "other")
        slats(9, 13, N, side)
        side.r(0, 99, 8.75, 9, "base").r(0, 99, 9, 9.25, "wood", "other").r(0, 99, 12.5, 13, "wood", T)
        head = Wall("main")
        slats(11, 13, W, head)
        head.r(0, 99, 10.75, 11, "main", L).r(0, 99, 12.5, 13, "wood", T)
        if front:
            c.mark = 2
            c.b(0, N, W - 1, W, 0, 13, Wall("main").e(6.5, 25, 6.5, .25, 0, 99, "main", "other").r(0, 99, 5.5, 5.75, "main", "other"), None, None)
            c.mark = 1
            for u in (0, W - 2):
                head.r(u, u + 2, 0, 10.75, "metal").r(u, u + .25, 0, 10.75, "metal", T).r(u + 1.75, u + 2, 0, 10.75, "metal", L)
                for z in (2.5, 5.25, 8):
                    head.r(u, u + 2, z, z + .25, "metal", L)
            c.b(0, .5, 0, W, 0, 13, None, gate(head, W, 4, 9, None), None)
        else:
            f = head.r(0, 99, 0, 5.75, "metal").e(0, W, 2, 1, 0, 5.75, "wood", L).e(.75, W, 2, .25, 0, 5.75, "wood", R).e(1, W, 2, .25, 0, 5.75, "metal", T)
            f.r(0, 99, 5.5, 6, "main", T).r(0, 99, 5.25, 5.5, "base")
            for u in (0, 8, 16, 23):
                f.r(u, u + 1, 0, 11, "wood").r(u, u + .25, 0, 11, "wood", T).r(u + .75, u + 1, 0, 11, "wood", L)
            c.b(0, .5, 0, W, 0, 13, None, f, None)
        c.b(0, N, 0, 1, 0, 13, side, None, None)
        n, m = px(N), px(W)
        top = Face("roof")
        for p in (6.5, 13, 19.5):
            top.rect(px(p) - 2, px(p) - 1, 0, m, "roof", L).rect(px(p) - 1, px(p) + 1, 0, m, "wood", T).rect(px(p) + 1, px(p) + 2, 0, m, "wood", L)
        for q in (8, 16):
            top.rect(0, n, px(q) - 1, px(q) + 1, "wood", T).rect(0, n, px(q) - 2, px(q) - 1, "wood", L)
        top.rect(0, 3, 0, m, "wood", T).rect(n - 3, n, 0, m, "wood", T).rect(0, n, 0, 3, "wood", T).rect(0, n, m - 3, m, "wood", T)
        top.rect(3, 4, 3, m - 3, "wood", L).rect(3, n - 3, 3, 4, "wood", L)
        c.b(0, N, 0, W, 13, 13, None, None, top)
        c.layer()
        for q, h in ((8.75, 5), (10.75, 5.75), (12.75, 5.25)):
            p = .75 if front else 24.75
            c.b(p - .25, p + .75, q - .25, q + .75, 13, 13.5, "wood")
            c.b(p, p + .5, q, q + .5, 13.5, 13 + h, "wood")
        if front:
            far_post(c, W)
        return c
    return make


SHEETS = {"shipdepots": (ship, True), "tramdepots": (tram, False), "monoraildepots": (monorail, True), "maglevdepots": (maglev, True)}


# --- the rail waypoint: a signal box, and the relay hut on the other side of the track ---
def hut(c, p, q):
    side = Wall("main").r(0, 99, 0, .5, "main", "other").r(0, 99, 3.5, 3.75, "base")
    c.b(p, p + 4, q, q + 6, 0, 3.75, Wall("main").r(0, 99, 3.5, 3.75, "base").r(1, 3, .5, 3, "wood").r(1, 1.25, .5, 3, "wood", L).r(2, 2.25, .5, 3, "wood", L), side.e(2, 6, 2, .25, 0, 3.5, "main", L), None)
    c.b(p - .25, p + 4.25, q - .25, q + 6.25, 3.75, 4.5, "roof", "same", "roof")
    return c


def rodding(c, p, q0, q1, step=2.):
    """Rods to the points, on small stools."""
    c.b(p, p + .5, q0, q1, .75, 1.25, "wood")
    for q in np.arange(q0 + .25, q1, step):
        c.b(p - .25, p + .75, q, q + .75, 0, .75, "wood")


def signal_box(flip=False):
    c = Works(0, 9, 51, 64)
    c.skin = None
    hut(c, -2, 24)
    c.pipe([(.5, 19, .5), (.5, 22, .5), (0, 24, .5)], .3)
    stone = Wall("main").r(0, 99, 0, .5, "main", "other")
    long = Wall("main").r(0, 99, 0, .5, "main", "other")
    for z in (2, 4):
        stone.r(0, 99, z, z + .25, "main", "other")
        long.r(0, 99, z, z + .25, "main", L)
    long.r(13, 15.5, 0, 5, "wood").r(13, 15.5, 5, 5.25, "main", L).r(15.25, 15.5, 0, 5, "wood", T).r(14.75, 15, 2.25, 2.5, "metal", T).r(13.25, 14.25, 3, 4.5, "glass")
    c.b(0, 7, 0, 19, 0, 6, stone, long, None)
    left, right = Wall("alt").r(0, 99, 6, 6.25, "metal", L), Wall("alt").r(0, 99, 6, 6.25, "metal", L)
    left.win(1.5, 6, 7, 12.25, 2, 2, "metal", wall="alt", deep=.75, sill=.5, wide=.25)
    for u in (2.5, 8.5, 14.5):
        right.win(u, u + 3.75, 7, 12.25, 2, 2, "metal", wall="alt", deep=.75, sill=.5, wide=.25)
    for u in (0, 6.75, 12.75, 18.75):
        right.r(u, u + .75, 6.25, 13, "alt", T)
    c.b(-.25, 7, -.25, 19.5, 6, 13.25, left, right, None)
    gable = Wall("alt")
    c.wall(*c.at(px(7), px(-.25)), *c.at(px(-.25), px(-.25)), px(13), px(16), cut(gable, [(0, 13.4), (3.6, 15.6), (7.3, 13.4)]), L, "back")
    c.pitched(-1, 7.75, -1, 20.25, 13, 2.75, "q", trim="metal", eave="metal")
    c.b(3.1, 3.7, -1, 20.25, 15.5, 16.1, "wood")
    rodding(c, -1.75, -.5, 23.5)
    return c


def relay():
    c = Works(0, 51, 49, 64)
    c.skin = None
    c.pipe([(4.5, -12, .5), (3.5, -12.3, .5), (3, -11.5, .5), (3, 0, .5)], .35, split=.1)
    return hut(c, 0, 0)


def waypoint(name):
    return {(1 + 65 * x, 1 + 65 * y): ((signal_box, relay)[x](), y) for x in (0, 1) for y in (0, 1)}
