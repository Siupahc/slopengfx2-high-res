"""Industries of the arctic climate. Units are pixels of the 1x sprite."""
import numpy as np
from housekit import L, MATS, R, T, House, Wall, px  # noqa: F401
from industries_temperate import NOTHING, cattle_barns, hay_barn, pig_pen, silos, slopes, trusses  # noqa: F401
from workskit import Shed, Works, boards, grille, hump_face, humps, melt, ribs  # noqa: F401


# --- farm ---
def timbered(c, p, q):
    """One of the two timber-framed houses, p and q: its front corner."""
    def frame(n, sills, posts, windows=()):
        f = Wall("alt").r(0, 99, 0, .5, "alt", "other")
        for z in sills:
            f.r(0, 99, z, z + .75, "wood").r(0, 99, z + .5, z + .75, "wood", T)
        for u, z0, z1 in posts:
            f.r(u, u + .75, z0, z1, "wood")
        for u0, u1, z0, z1 in windows:
            f.r(u0 - 1, u1 + 1, z0 - .25, z1 + .25, "wood").e(u0 - 1, u1 + 1, .5, .25, z0, z1, "wood", L).glass(u0, u1, z0, z1, 2, 2, "pale").r(u0 - 1, u1 + 1, z0 - .5, z0 - .25, "wood", T)
        return f
    # The tall part behind.
    tall = frame(10, (11, 16.5), ((0, 0, 24), (9, 11, 19), (4.5, 20, 24)), ((3.5, 5.5, 12.5, 16), (3.5, 5.5, 17.75, 21)))
    c.shell(p + 10, p + 19.5, q, q + 11, 19, tall, frame(10, (17.5,), ((0, 0, 19), (5, 17, 19), (10, 17, 19))), gl=4.75, floor=False)
    c.pitched(p + 9.25, p + 20.25, q - .5, q + 11.5, 18.5, 5.25, "q", "roof", trim="wood", eave="wood")
    # The front part.
    left = frame(10, (6.5, 11), ((0, 0, 16), (9.25, 0, 16), (4.5, 16, 19)), ((1.75, 3.75, 1.5, 5.25), (5.5, 7.25, 7.75, 10.5)))
    left.r(5.75, 8.25, .25, 5.75, "wood", R).r(6, 8, .25, 5.5, "wood").r(6.25, 7.75, 3.25, 5, "glass").r(6.25, 7.75, 1, 2.75, "wood", L)
    right = frame(10, (), ((0, 0, 16),), ((3.75, 5.75, 1.75, 5.25), (7.75, 9.25, .75, 4.75), (7.75, 9.25, 8.5, 12)))
    right.r(0, 3.5, 6.5, 7.25, "wood").r(0, 3.5, 11, 11.75, "wood").r(3, 3.75, 6.5, 11.75, "wood").r(0, 3.5, 7, 7.25, "wood", T).r(0, 3.5, 11.5, 11.75, "wood", T)
    c.shell(p, p + 10, q, q + 11, 15.25, left, right, gl=4.75, floor=False)
    c.pitched(p - .75, p + 10.75, q - .5, q + 11.5, 14.75, 5.25, "q", "roof", trim="wood", eave="wood")
    for a, z in ((p + 5, 19.75), (p + 14.75, 23.5)):  # finials
        for b in (q - .5, q + 11):
            c.b(a - .25, a + .25, b, b + .5, z - .5, z + 2, "wood", "same", Wall("wood", T))
    # The veranda with its steps.
    c.b(p + 10.5, p + 20, q - 2.5, q, 3.5, 4.25, "alt", "same", Wall("alt", T))
    under = Wall(None).e(0, 10, 2, .5, 0, 3.5, "alt").r(0, 99, 1.5, 2, "alt")
    c.b(p + 10.5, p + 20, q - 2.5, q - 2.25, 0, 3.5, under, None, None)
    door = Wall(None).r(5, 7.5, 4.25, 9.5, "wood").r(5.25, 7.25, 4.5, 9.25, "wood").r(5.5, 7, 7, 9, "glass").r(1.5, 3.5, 5.75, 9, "wood").glass(1.75, 3.25, 6, 8.75, 1, 2, "pale")
    c.b(p + 10, p + 19.5, q - .1, q, 4.25, 10, door, None, None)
    for a in (10.5, 14, 17, 19.5):
        c.b(p + a, p + a + .5, q - 2.5, q - 2, 4.25, 9, "alt")
    c.rail(p + 17, q - 2.25, p + 10.5, q - 2.25, 4.25, 2, 1, "alt")
    c.surface(p + 9.75, p + 20.75, q - 3.25, q + .1, lambda a, b: 8.75 + (b - q + 3.25) * .75, lambda a, b: np.where((b < q - 3) | (((a - p) * 4).astype(int) % 6 == 0), MATS["main"][R], MATS["main"][T]))
    for k in range(6):  # steps
        c.b(p + 17.25, p + 19.75, q - 3 - k * .75, q - 2.25 - k * .75, 0, 3.5 - k * .6, "alt", "same", Wall("alt", T))
    for a in (17, 19.75):
        c.pipe([(p + a, q - 7, 2.2), (p + a, q - 2.5, 6.25)], .25, "alt").b(p + a - .2, p + a + .2, q - 7.2, q - 6.8, 0, 2.5, "alt")


def timbered_farm(stage):
    if stage:
        return None
    c = Works(stage, 73, 73.5, 80.75, 96)
    timbered(c, 36, 0)
    # The lower part between the two.
    f = Wall("alt").r(0, 99, 0, .5, "alt", "other").r(0, 99, 3, 3.75, "wood").r(0, 99, 7, 7.75, "wood").r(0, 99, 7.5, 7.75, "wood", T).e(3.5, 17, 4.5, .75, 0, 7.5, "wood")
    for u in (5.25, 9.75):
        f.r(u - 1, u + 3, 3.75, 7, "wood").glass(u, u + 2, 4, 6.75, 2, 1, "pale")
    c.shell(18, 38, 5.5, 13, 8, f, Wall("alt"), floor=False)
    c.pitched(19, 37, 4.75, 17, 7.75, 6, "p", "roof", eave="wood")
    timbered(c, 0, 0)
    return c


def trimmed_barns(stage):
    return cattle_barns(stage, "wood")


FARM = [timbered_farm, trimmed_barns, hay_barn, silos, pig_pen]


# --- bank ---
def bank(stage):
    c = Works(stage, 33, 68, 80, 96)
    P, Q = 21, 42

    def bricks(us, corner=True):
        f = Wall("main").r(0, 99, 0, .75, "main", "other").r(0, 99, .75, 1, "main", T)
        for u in us:
            for z, zz in ((3.5, 10.5), (17, 22.75)):
                f.win(u, u + 2.5, z, zz, 2, 3, "pale", True, "main", deep=.5, sill=.75, wide=.25)
        for z, zz in ((10.75, 13.75), (22.75, 26)):
            f.r(0, 99, z, zz, "alt").r(0, 99, z, z + .25, "alt", "other").r(0, 99, z + 1, z + 1.25, "alt", "other").r(0, 99, zz - .5, zz, "alt", T)
        return f
    left, right = bricks(range(1, 21, 4)), bricks((1.25, 38.25))
    # The portico: glass behind, columns before it.
    glass = Wall("glass").r(0, 99, 0, 3, "alt")
    for u in range(4, 40, 4):
        glass.r(u - .25, u, 3, 23, "glass", "other")
    for z in (9, 16.75):
        glass.r(0, 99, z, z + .5, "metal", L)
    glass.r(12.25, 19, 3, 23, "glass").r(12.25, 18.5, 9, 9.75, "metal").r(12.25, 18.5, 16.75, 17.5, "metal")
    for u in (12.25, 15, 17.75):
        glass.r(u, u + .75, 3, 23, "metal").r(u, u + .25, 3, 23, "metal", T)
    c.b(0, P, 0, Q, 0, 26, left, right, None)
    c.b(0, .25, 5, 37, 0, 23, None, glass, None)
    for u in (6, 10, 14, 24, 28, 32):
        c.layer()
        shaft = Wall("alt").r(0, .75, 0, 99, "alt", "other").r(2.25, 2.5, 0, 99, "alt", T).r(1.25, 1.5, 0, 99, "alt", "other").r(1.75, 2, 0, 99, "alt", "other")
        c.b(-.25, .25, u, u + 3, 3, 23, "alt", shaft, None)
        c.b(-.75, 0, u - .25, u + 3.25, 3, 4, "alt", Wall("alt").r(0, 9, 3.75, 4, "alt", T), Wall("alt", T))
        c.b(-.75, 0, u - .25, u + 3.25, 21.75, 23, "alt", Wall("alt").r(0, 9, 22.75, 23, "alt", T).r(0, 9, 21.75, 22, "alt", L), None)
    c.layer()
    for k in range(4):  # steps
        c.b(-4 + k, 0, 5 + k * .25, 37 - k * .25, k * .75, k * .75 + .75, "alt", Wall("alt").r(0, 99, k * .75, k * .75 + .25, "alt", "other"), Wall("alt", T))
    # Cornices stand out a little.
    for z, zz, parts in ((23, 26, ((0, Q),)), (11, 13.75, ((0, 5), (37, Q)))):
        for q0, q1 in parts:
            f = Wall("alt").r(0, 99, zz - .5, zz, "alt", T).r(0, 99, z, z + .5, "alt", "other").r(0, 99, z + 1.25, z + 1.5, "alt", "other").e(0, 99, 1.5, .5, z + .5, z + 1.25, "alt", "other")
            if q0 == 0:
                c.b(-.75, P + .25, -.75, 0, z, zz, f, None, Wall("alt", T))
            c.b(-.75, 0, q0 - .75 * (q0 == 0), q1 + .5 * (q1 == Q), z, zz, None, f, Wall("alt", T))
    c.b(0, P - .5, 0, Q - .5, 26, 26, None, None, Wall("roof", T).e(8, 99, 8, .25, -999, 999, "roof", R))
    c.b(P - .5, P + .25, -.75, Q + .5, 25, 26, "alt", "alt", Wall("alt", T)).b(-.75, P, Q - .5, Q + .25, 25, 26, "alt", "same", Wall("alt", T))
    # Dome.
    p, q = 10.5, 21

    def ribs_(a, z, tone):
        near = np.abs((a + 11.25) % 22.5 - 11.25)
        out = np.full(a.shape, MATS["wood"][tone])
        out = np.where(near < 2.2, MATS["wood"][T if tone != T else R], out)
        return np.where((near >= 2.2) & (near < 3.6), MATS["wood"][L if tone != L else R], out)
    c.round(p, q, 12, 26, 27, "alt", "alt", ramp=(-.45, None))
    c.turned(p, q, [(27, 11.4), (29, 11.2), (31, 10.3), (33, 8.8), (35, 6.6), (36.5, 4.4), (37, 3.4)], ribs_, "wood", ramp=(-.4, .5), degrees=True)
    c.round(p, q, 3.9, 37, 38, "alt", "alt", ramp=(-.45, None))
    lamp = Wall("wood").e(-9, 9, 1.5, .75, 38.25, 40.75, "glass")
    c.round(p, q, 3.2, 38, 41, lamp, "wood", ramp=(-.4, .5))
    c.turned(p, q, [(41, 3.6), (42, 2.9), (43.5, 1.2), (44, .5)], "wood", None, ramp=(-.4, .5))
    c.b(p - .25, p + .25, q - .25, q + .25, 44, 48, "alt")
    for u in (9.5, 15.5, 21.5, 27.5, 33.5):  # flagpoles
        c.b(-.25, .25, u, u + .5, 26, 33, "alt").b(-.5, .5, u - .25, u + .75, 26, 26.75, "alt")
    return c


BANK = [bank]


# --- gold mine ---
def lean_to(c, p0, p1, q0, q1, z0, z1, step=4., trim="metal", mat="roof", open_=False):
    """A roof that falls towards us on the right: z0 at its lower edge (p0), z1 at the upper one. Ribs in the colour of the trim."""
    m, t = MATS[mat], MATS[trim]

    def height(p, q):
        return z0 + (p - p0) / (p1 - p0) * (z1 - z0)

    def cover(p, q):
        k = (q - q0) % step
        out = np.full(p.shape, -1 if open_ else m[R])
        if not open_:
            out[np.abs(k - step / 2) < .15] = m[L]
        out[(k < .7) | (q > q1 - .7) | (p < p0 + .8) | (p > p1 - .6)] = t[R]
        out[(k > .45) & (k < .7) | (p > p1 - .3) | (p > p0 + .5) & (p < p0 + .8)] = t[T]
        out[(k < .25) & (p > p0 + .5) & (p < p1 - .5)] = t[L]
        return out
    c.surface(p0, p1, q0, q1, height, cover)
    c.b(p0 - .05, p0, q0, q1, z0 - .9, z0, None, Wall(trim).r(0, 99, z0 - .9, z0 - .65, trim, L), None)
    n = p1 - p0

    def verge(u, z, tone):
        top = z0 + u / 4 / n * (z1 - z0)
        out = np.where((z / 4 < top) & (z / 4 > top - 1), t[L], -1)
        return np.where((out > 0) & (z / 4 > top - .35), t[T], out)
    return c.b(p0, p1, q0 - .05, q0, min(z0, z1) - 1, max(z0, z1) + .5, verge, None, None)


def plank(step=2.):
    return Wall("alt").e(0, 99, step, .25, 0, 99, "alt", "other")


def door(f, u0, u1, z=4.):
    f.r(u0 - .5, u1, 0, z + .5, "alt", T).r(u1, u1 + .75, 0, z, "alt", "other").r(u0, u1, 0, z, "metal")
    return f.r(u0 + (u1 - u0) / 2, u0 + (u1 - u0) / 2 + .25, 0, z, "metal", L).r(u0, u1, z - .25, z, "metal", L).r(u0, u0 + .25, 0, z, "metal", T)


def sloped(face, z0, z1, n):
    """A wall whose upper edge rises from z0 to z1 along its n units."""
    return lambda u, z, tone: np.where(z / 4 < z0 + (u + .5) / 4 / n * (z1 - z0), face(u, z, tone), -1)


def gold_mine(stage):
    if stage == 2:
        return None
    c = Works(stage, 125, 37, 147.75, 256)
    # The mouth of the mine: an open shed.
    c.b(10.5, 11, 0, 17, 0, 12, None, plank(), None)
    left = plank().r(0, 99, 5, 5.5, "alt", "other")
    for u in (3, 7):
        left.rect(px(u), px(u + 1), 0, px(1.5), None)
    c.b(0, 11, 0, .5, 0, 13, sloped(left, 7.5, 12.5, 11), None, None)
    c.b(0, .5, 0, 7.75, 0, 7.5, None, plank().r(7, 7.75, 0, 9, "alt", T), None).b(0, .75, 15, 17, 0, 7.5, "alt", "same", None).b(0, .5, 7, 17, 5.25, 7.5, None, Wall("alt").r(0, 99, 5.25, 5.75, "alt", "other"), None)
    lean_to(c, -.5, 11.5, -.4, 17.4, 7.5, 12.75, open_=bool(stage))
    # The hall in front.
    d = Works(stage, 125, 138, 147.75, 256)
    P, Q = 31.5, 13.5
    side = plank(3).r(0, 99, 7.75, 9, "metal").r(0, 99, 8.75, 9, "metal", T).r(0, 99, 7.75, 8, "metal", L)

    def end(near):
        f = plank(3).r(0, 99, 7.75, 20, "metal").e(1, 99, 2, .75, 8, 20, "metal", "other" if near else L).r(0, 99, 7.5, 7.75, "metal", L)
        return door(door(f, 2, 4), 8, 10)
    d.shell(0, P, 0, Q, 9, side, end(True), gr=3.75, inner=(side, end(False)), floor=False, edge="metal" if stage else None)
    if not stage:
        d.pitched(-.6, P + .4, -.6, Q + .6, 8.75, 4.25, "p", "roof", trim="metal", eave="metal")
        for a in (7.5, 21.5):  # raised roof lights
            m, t = MATS["roof"], MATS["metal"]

            def high(p, q):
                return 9.9 + (q + .4) / 7.15 * 4

            def cover(p, q, a=a):
                k = p - a
                out = np.full(p.shape, m[L])
                out[(np.abs(k - 1.4) < .13) | (np.abs(k - 2.8) < .13) | (np.abs(q - 3) < .15)] = m[R]
                out[(k < .5) | (k > 3.9) | (q > 6) | (q < .3)] = t[R]
                out[(k < .25) | (q > 6.3)] = t[T]
                out[q < .05] = t[L]
                return out
            d.surface(a, a + 4.4, -.2, 6.75, high, cover)
    # The office with its porch.
    e = Works(stage, 224, 86, 147.75, 256)
    main = plank().r(9.75, 16.25, 2.75, 9.25, "wood").r(9.75, 16.25, 9, 9.25, "wood", T).r(9.75, 16.25, 2.75, 3, "wood", "other").glass(10.5, 15.5, 3.5, 8.5, 3, 3, "wood", False)
    e.b(6, 12, 0, .5, 0, 17, sloped(plank(), 12, 15.5, 6), None, None).b(6, 6.5, 0, 18, 0, 12, None, main, None)
    lean_to(e, 5.5, 12.4, -.4, 18.4, 12, 15.75)
    e.b(0, 6, 0, .5, 0, 14, sloped(plank(), 7.5, 11, 6), None, None).b(0, .5, 0, 6, 0, 7.75, None, door(plank(), 2, 4), None)
    e.layer()
    lean_to(e, -.5, 6, -.4, 6.4, 7.5, 11, 3)
    parts = [d, e]
    if not stage:
        h = Works(stage, 92, 95, 147.75, 256)
        h.b(0, 6, 0, 6, 0, 13, sloped(plank(), 8, 11, 6), None, None).b(0, .5, 0, 6, 0, 8, None, door(plank(), 2, 4), None)
        lean_to(h, -.5, 6.4, -.4, 6.4, 8, 11.25, 6.6)
        lake(c)
        parts.append(h)
    for v in parts:
        ok = v.code != 0
        c.over[ok] = 0
        c.code[ok] = v.code[ok]
    return c


def lake(c):
    """Still water: upstream's own ripples at their own size, within a rounded outline."""
    from pathlib import Path

    from PIL import Image
    a = np.asarray(Image.open(Path(__file__).resolve().parents[2] / "graphics/industries/arctic/64/goldmine_overlaynormal.png").convert("RGBA"))[1:148, 1:257]
    wet = np.kron(a[..., 3] > 0, np.ones((4, 4))).astype(float)
    from workskit import blur
    inside = blur(wet, 5) > .5
    ys, xs = np.nonzero(inside)
    deep = (28, 68, 140)
    dark = np.all(a[..., :3] == deep, 2) & (a[..., 3] > 0)
    # Broad patches follow the 1x picture, the ripples lie flat.
    wide = blur(np.kron(dark, np.ones((4, 4))).astype(float), 3)[ys, xs]
    ripple = ((ys * 7 + (xs + 3 * (ys // 2 % 5)) // 5 * 3) % 11 < 4) & ((xs + ys * 3) % 13 < 9)
    tones = np.array([(32, 68, 112), (36, 72, 116), (40, 76, 120), (44, 80, 124), (48, 84, 128)])
    small = a[ys // 4, xs // 4, :3]
    small[a[ys // 4, xs // 4, 3] == 0] = deep
    pick = np.where((np.abs(small.astype(int) - deep).sum(1) == 0)[:, None], tones[(xs // 6 + ys // 2 * 2) % 5], small)
    out = np.where((ripple & (wide < .55))[:, None], pick, deep)
    c.over[ys, xs] = np.concatenate([out, np.full((len(ys), 1), 255)], 1).astype(np.uint8)


GOLDMINE = [gold_mine]


# --- winch of the gold mine, turning ---
def head_frame(c, q, low, bars=(19,), stays=((20, 31),), H=38.5):
    """One of the two upright frames along p, from height `low` up to the wheel."""
    P = 1.25
    for p in (P + 6.75, P):
        c.b(p, p + 1.75, q, q + 1.25, low, H, "metal")
    c.b(P, P + 8.5, q, q + 1.25, H, H + 1.25, "metal")
    for z in bars:
        c.b(P, P + 8.5, q, q + 1.25, z, z + 1, "metal")
    for a, b in stays:
        c.pipe([(P + 7.5, q + .5, a), (P + 1, q + .5, b)], .7)


def head_wheel(c, turn):
    """The rope drum between the frames."""
    c.layer()
    pc, zc, rad = 5.1, 39., 8.
    x, y = (c.px + .5) / 4, (c.py + .5) / 4
    s = MATS["steel"]
    for q in np.arange(8, 2.4, -.125):
        p = 31 + q - x
        u, v = p - pc, 60 - y - (p + q) / 2 - zc
        d = np.hypot(u, v)
        edge = min(abs(q - n) for n in (8, 6.5, 5.2, 4, 2.5))
        lit = -u * .5 + v > rad * .55
        code = np.where(edge < .2, np.where(lit, s[T], s[R]), np.where(lit & (np.abs(-u * .5 + v - rad * .8) < .8), s[R], s[L]))
        c._put(d < rad, np.float64(q * -1), code)
        if abs(q - 8) < .1 or abs(q - 2.5) < .1:
            a = (np.degrees(np.arctan2(v, u)) + turn * 15) % 45
            near = np.minimum(a, 45 - a) * np.pi / 180 * d
            spoke = np.where(near < .55, np.where(a < 22.5, s[R], s[T]), s[L])
            code = np.where(d > rad - .5, np.where(u - v < 0, s[T], s[R]), np.where(d > rad - 1.4, s[R], np.where(d > rad - 1.75, s[L], spoke)))
            code = np.where(d < 1.7, np.where(u - v < 0, s[T], s[R]), code)
            code = np.where(d < .7, 310, code)
            c._put(d < rad, np.float64(q * -1 + .05), code)
    return c.layer()


def head_ropes(c, turn, more=(0, 0)):
    """Two ropes with their running twist; everything steel gets its final colour. more: how much further each one goes."""
    s = MATS["steel"]
    ends = (58.5 + more[0], 50 + more[0] * 2), (54 + more[1], 51.8 + more[1] * 2)
    for path in ([(32.8, 6.1), (35, 6.2), (37.2, 8), (39.8, 12.6), ends[0]], [(28.6, 8.4), (30.6, 8.4), (32.6, 10), (35, 14.2), ends[1]]):
        for off, w, code in ((-.7, .8, 310), (0, 1.1, MATS["roof"][L]), (.7, .6, MATS["roof"][L])):
            c.stroke([(a + off, b) for a, b in path], w, code)
        (xa, ya), (xb, yb) = path[-2:]
        n = np.hypot(xb - xa, yb - ya)
        t = ((c.px + .5) / 4 - xa) * (xb - xa) / n + ((c.py + .5) / 4 - ya) * (yb - ya) / n
        o = ((c.px + .5) / 4 - xa) * (yb - ya) / n - ((c.py + .5) / 4 - ya) * (xb - xa) / n
        k = (t - turn * 2 + o * 1.2) % 6
        on = (t > -4) & (t < n - .3) & (o > .05) & (o < .95)
        twist = on & (k < 1.6)
        c._put(twist, np.float64(1), np.full(k.shape, s[T]))
        c.dye(twist, (184, 184, 184)).dye(on & (k >= 1.6) & (k < 3), (116, 116, 116))
    for code, rgb in ((s[L], (52, 60, 72)), (s[R], (88, 96, 112)), (s[T], (132, 140, 152)), (310, (32, 32, 32))):
        c.dye((c.code == code) & (c.over[..., 3] == 0), rgb)
    return c


def winch(turn):
    def make(stage):
        c = Works(stage, 31, 60, 74.75)
        slats = Wall(None)
        for z in (0, 3):
            slats.r(1.5, 12, z, z + 1.75, "wood").r(1.5, 12, z + 1.25, z + 1.75, "wood", T)
        slats.r(7, 8, 0, 7, "metal").r(1.5, 12, 6, 7, "wood", T)
        c.b(0, 13, .75, 1, 0, 7, slats, None, None).b(.75, 1, 0, 13, 0, 7, None, slats, None)
        for p, q in ((11, 0), (0, 11), (0, 0)):
            c.b(p, p + 2, q, q + 2, 0, 8, "metal")
        side = Wall("main").r(0, 99, 7, 7.5, "main", "other").e(3.5, 14, 3.5, .25, 7.5, 17.25, "main", "other").r(0, 99, 17, 17.25, "main", "other").r(0, 99, 17.25, 18, "main", T)
        c.b(13, 13.25, 0, 14, 12, 18, None, Wall("main"), None).b(0, 14, 13, 13.25, 12, 18, Wall("main"), None, None)
        c.floor(.25, 13, .25, 13, 13, "main", L)
        P = Q = 1.25
        head_frame(c, 8.5, 15)
        c.b(P, P + 1.5, Q, 9, 19, 20, "metal").b(P + 7, P + 8.5, Q, 9, 19, 20, "metal")
        c.pipe([(P + 1, 2.5, 20), (P + 1, 8.5, 31)], .7)
        c.rim_(0, 14, 0, 14, 17.75, 18, 1, "main")
        head_wheel(c, turn)
        head_frame(c, Q, 15)
        c.layer()
        c.b(0, 14, 0, .25, 7, 18, side, None, None).b(0, .25, 0, 14, 7, 18, None, side, None)
        c.b(0, 14, 0, 1, 18, 18, None, None, Wall("main", T)).b(0, 1, 0, 14, 18, 18, None, None, Wall("main", T))
        return head_ropes(c, turn)
    return make


GOLDMINEWINCH = [winch(k) for k in range(3)]


# --- food processing plant ---
def panes(f, u0, u1, z0, z1, step=2.25, frame="wood"):
    """A long window: a coloured frame with a light sill, upright bars, panes with one cross bar."""
    f.r(u0, u1, z0, z1, frame, "other").r(u0, u1, z0, z0 + .75, frame, T).r(u0, u1, z0 - .25, z0, frame, "other")
    n = max(int(round((u1 - u0 - .5) / step)), 1)
    w = (u1 - u0 - .5) / n
    for k in range(n):
        f.r(u0 + .5 + k * w - .25, u0 + .5 + k * w + .25, z0 + .75, z1 - .5, frame).glass(u0 + .75 + k * w, u0 + .25 + (k + 1) * w, z0 + 1, z1 - .75, 1, 2, frame, False)
    return f


def roof_light(c, p0, p1, q0, q1, z0, z1, mat="main", frame="wood"):
    """A glazed lean-to on a roof, falling towards the right."""
    m, t = MATS[mat], MATS[frame]

    def cover(p, q):
        a, b = (p - p0) / (p1 - p0), (q - q0) / (q1 - q0)
        out = np.full(p.shape, m[T])
        out[(p + q * 1.7) % 3.6 < .45] = m[R]
        out[(np.abs(b - .5) * (q1 - q0) < .4) | (np.minimum(b, 1 - b) * (q1 - q0) < .5) | (np.minimum(a, 1 - a) * (p1 - p0) < .5)] = t[T]
        return out
    c.surface(p0, p1, q0, q1, lambda p, q: z0 + (p - p0) / (p1 - p0) * (z1 - z0), cover)
    side = sloped(Wall("alt"), z0, z1, p1 - p0)
    c.b(p0, p1, q0 - .05, q0, min(z0, z1) - 1.5, z1 + .5, side, None, None)
    return c.b(p0 - .05, p0, q0, q1, z0 - .75, z0, None, Wall("wood").r(0, 99, 0, 99, "wood", R), None)


def battens(k, tint, w=.8):
    """Rounds the battens of a panelled roof: k is the way from the start of one. Light in front, a soft shadow behind."""
    out = np.where(k < 1.8, 128, tint)
    out[k < .3] = 90
    out[(k >= .3) & (k < .55)] = 230
    out[(k >= w + .55) & (k < w + .8)] = 90
    for s in (2.65, 4.15):  # joints between the sheets
        out[(k >= s) & (k < s + .25)] = 196
        out[(k >= s + .25) & (k < s + .5)] = 72
    return out


def kitchen_hall(stage):
    c = Works(stage, 30, 73.5, 74.75)
    if stage == 2:
        return c.floor(0, 14, 0, 33).floor(26, 30, 0, 33)
    P, Q, ridge = 30, 33, 11
    left = Wall("alt").r(0, 99, 16, 16.5, "alt", "other").r(0, 99, 0, .5, "alt", "other").r(14, 25.5, 0, 7.5, None)
    for u0, u1 in ((2, 11), (12, 17), (18, 23), (24, 29.25)):
        panes(left, u0, u1, 10.5, 15)
    panes(left, 2, 11, 1, 5.5)
    right = Wall("alt").r(0, 99, 0, .5, "alt", "other").r(0, 99, 8.25, 8.5, "alt", "other").r(15.5, 15.75, 0, 99, "alt", "other").r(15.75, 16, 0, 99, "alt", T)
    panes(right, 17, 32.5, 2, 6.75), panes(right, 17, 32.5, 11, 15.75), panes(right, 4.5, 12, 15.5, 20)
    # The passage: its far wall and a pillar.
    c.b(25, 25.25, 0, 10, 0, 7.5, None, Wall("alt").r(1.5, 2.5, 0, 9, "wood").r(1.5, 1.75, 0, 9, "wood", T), None)
    gable = [(0, .5), (ridge, 10.5), (P, 1)]
    if stage:
        c.floor(0, 14, 0, 33).floor(26, 30, 0, 33)
        c.shell(0, P, 0, Q, 17, left, right, gl=gable, inner=(left, left), floor=False)
        c.b(0, .5, 0, 15.5, 17, 22.5, None, right, Wall("alt", T))
        return trusses(c, (24, 12), [(0, 17), (ridge, 27.5), (P, 18)])
    c.shell(0, P, 0, Q, 17, left, right, gl=gable, inner=(left, left), floor=False)
    m = MATS["roof"]
    us, zs = [-.6, ridge, P + .6], [17, 27.75, 17.75]

    def gable_boards(u, z, tone):
        v = (u + .5) / 4
        out = np.where((v % 2 < .5), m[R], m[L])
        return np.where((z / 4 < np.interp(v, us, zs)), out, -1)
    c.b(0, P, -.1, 0, 16.5, 29, gable_boards, None, None)

    def cover(p, q):
        near = p < ridge
        out = np.where(near, m[R], m[L])
        k = (q + .6) % 5.8
        out[k < .8] = m[T]
        out[(k >= .8) & (k < 1.4)] = m[L]
        out[~near & (k >= .8) & (k < 1.4)] = 310
        out[near & (np.abs((p + .6) % 4 - 3.8) < .12) & (k > 1.4)] = m[L]
        out[np.abs(p - ridge) < .4] = m[T]
        out[(q < -.2) | (p < -.3)] = m[T]
        out[(p > P + .3)] = m[T]
        return out
    skin = c.texture("q", ridge, -.6, -.6, P + .6, "panels")
    c.surface(-.6, P + .6, -.6, Q + .5, lambda p, q: np.interp(p, us, zs), cover, tint=lambda p, q: battens((q + .6) % 5.8, skin(p, q)))
    c.b(-.65, -.6, -.6, Q + .5, 16.25, 17, None, Wall("roof", L), None)
    # The tower at the corner with its roof light.
    c.layer()
    front, side = Wall("alt"), Wall("alt").r(0, 99, 17, 17.25, "alt", "other")
    panes(side, 4.5, 12, 15.5, 20)
    c.b(0, 7, 0, 15.5, 15.75, 22.5, front, side, Wall("main", T)).rim_(0, 7, 0, 15.5, 22, 22.75, .75, "alt")
    c.b(0, 7, 0, .25, 16, 17, front, None, None)
    roof_light(c, 1, 5.5, 4, 13, 23.5, 27)
    for x, y, top, r in ((52, 37, 14.5, 3), (46, 39.5, 22.5, 3)):
        p, q = c.on(x, y - 1.5, 22)
        c.b(p - 3, p + 3.5, q - 3, q + 3.5, 20.5, 22.25, "alt", "same", Wall("alt", T).rect(0, 26, 0, 1, "alt"))
        chimney(c, x, y, top, r)
    return c


def chimney(c, x, y, top, r=3.):
    """A round stack that stands at x, y on the picture (whatever its true height) and ends at top."""
    p, q = c.on(x, y - r / 2)
    h = y - r / 2 - top
    f = Wall("alt").r(-99, 99, h - 1.25, h, "alt", T).r(-99, 99, h - 1.5, h - 1.25, "alt", L).r(-99, 99, 0, 1, "alt", T)
    for z in np.arange(6, h - 3, 6):
        f.r(-99, 99, z, z + .25, "alt", L)
    c.layer().round(p, q, r, 0, h, f, None, ramp=(-.3, .35))
    return c.ring(p, q, r, h, "alt", T, .6).hole(p, q, r - .6, h, "alt", L)


def posts_fence(c, a, b, n, h=4., mat="wood", w=1):
    """Low fence between two points of the ground, along p or q."""
    a, b = max(a, b), min(a, b)
    f = Wall(None)
    along_q = abs(a[1] - b[1]) > .1
    length = abs(a[1] - b[1]) if along_q else abs(a[0] - b[0])
    for z in (h - 1, h - 2.5):
        f.r(0, length, z, z + .5, mat, R if z > h - 2 else "other").r(0, length, z + .25, z + .5, mat, T)
    p0, q0 = min(a[0], b[0]), min(a[1], b[1])
    if along_q:
        c.b(p0 + .4, p0 + .65, q0, q0 + length, 0, h, None, f, None)
    else:
        c.b(p0, p0 + length, q0 + .4, q0 + .65, 0, h, f, None, None)
    for k in range(n, -1, -1):
        d = (length - 1) * k / n
        p, q = (p0, q0 + d) if along_q else (p0 + d, q0)
        c.b(p, p + w, q, q + w, 0, h, mat)
    return c


FOOD = "industries/arctic/64/foodprocessingplant"


def packing(stage):
    """A narrow block with a small one in front, a yard between them."""
    c = Works(stage, 13, 62, 74.75)
    if stage == 2:
        return c.floor(0, 8, 0, 28).floor(-14, 0, 14, 28)
    left, right = Wall("alt").r(0, 99, 0, .5, "alt", "other"), Wall("alt").r(0, 99, 0, .5, "alt", "other")
    for z in (1, 10.25):
        panes(left, 2, 7, z, z + 5)
    panes(right, 2, 13, 10.25, 15), panes(right, 2, 7, 1, 6)
    if stage:
        c.floor(0, 8, 0, 28).floor(-14, 0, 14, 28)
        c.shell(0, 8, 0, 27, 21, left, right, inner=(left, right), floor=False)
    else:
        c.body(0, 8, 0, 27, 0, 22, left, right, roof=Wall("main", T), inner=(left, right), floor=False)
    front = Wall("alt").r(6, 9, 0, 6.5, "base").r(9, 9.75, 0, 6.5, "alt", R).r(0, 99, 0, .25, "alt", "other").r(5.75, 10, 6.5, 7, "alt", T)
    side = Wall("alt").r(0, 99, 0, .5, "alt", "other")
    panes(side, 6, 11, 1.5, 6.25)
    if stage:
        return c.shell(-14, 0, 14, 28, 13, front, side, inner=(front, side), floor=False)
    c.body(-14, 0, 14, 28, 0, 13.5, front, side, roof=Wall("roof", T), inner=(front, side), floor=False)
    c.felt(-13, -1, 15, 27, 12.5, "q")
    chimney(c, 23, 36, 10.5)
    c.layer()
    for q in (14.5, 3):
        roof_light(c, 1.25, 5.75, q, q + 8, 21.75, 25)
    c.layer()
    chimney(c, 41, 46, 24.5)
    # The yard: a wall, a fence, and a jet of chocolate.
    c.layer()
    melt(c, FOOD, (66, 1), (22, 54, 14, 9), 1.6)
    for off, w, rgb in ((0, 1.2, (108, 44, 24)), (0, .75, (148, 72, 56)), (.1, .25, (210, 146, 126))):
        x, y = (c.px + .5) / 4, (c.py + .5) / 4
        c.dye((np.abs(x - 28.5 - off) < w / 2) & (y > 50) & (y < 59.5), rgb)
    c.dye((np.abs((c.px + .5) / 4 - 28.5) < .9) & (np.abs((c.py + .5) / 4 - 49.6) < .6), (64, 64, 64))
    c.b(-19, 0, -.5, .5, 0, 4.5, Wall("alt").r(0, 99, 0, .25, "alt", "other").e(4, 19, 4, .25, 0, 4, "alt", "other"), "alt", Wall("alt", T))
    return posts_fence(c, (-19, 0), (-19, 28), 7, 4.5)


def silo(stage):
    c = Works(stage, 32.5, 57.5, 74.75)
    if stage == 2:
        return c.hole(0, 0, 10.4, 0)
    f = Wall("wood")
    f.e(-15, 16, 5, .25, 0, 99, "wood", L)
    c.round(0, 0, 10.4, 0, 30, f, None, ramp=(-2, None))
    for z in (6, 14, 22, 28.5):
        c.round(0, 0, 10.6, z, z + 2.25, Wall("metal").r(-99, 99, z + 1.75, z + 2.25, "metal", T), None, ramp=(-.62, .75))
    top = 30.75
    c.ring(0, 0, 10.6, top, "metal", T, .75).hole(0, 0, 9.85, top, "wood", R)
    if stage:
        return c.layer().hole(*c.on(32.5, 58.3), 9, top - 2, "roof", T)
    c.round(*c.on(32.5, 58.3), 9, top - 1.9, top - 1.9, "alt", None).hole(*c.on(32.5, 58.3), 9, top - 2.2, "alt", R)
    melt(c, FOOD, (131, 1), (23, 24, 19, 8), 1.2)
    x, y = (c.px + .5) / 4, (c.py + .5) / 4
    outside = ((x - 32.5) / 9.85) ** 2 + ((y - 26.75) / 4.9) ** 2 > 1
    c.over[outside] = 0
    # The ladder, in front of everything.
    c.layer()
    foot = 57.5 + 5.2 * np.sqrt(np.clip(1 - ((x - 32.5) / 10.6) ** 2, 0, 1)) + .4
    z = foot - y
    m = MATS["metal"]
    on = (x >= 28) & (x < 31) & (z >= 0) & (z < top + .5)
    code = np.where((x < 28.75) | (x >= 30.25), np.where((x < 28.25) | ((x >= 30.25) & (x < 30.5)), m[T], m[R]), np.where((z % 1.5) < .5, m[R], -1))
    c._put(on, z * 4 + 1, code)
    for x0, y1, top_, yy in ((18.75, 57, 40.5, 41.5), (16, 53, 30.5, 33.5)):
        c.stroke([(x0 + .1, y1), (x0 + .1, top_ + .4), (22, yy)], 1.9, "metal", L).stroke([(x0 + .35, y1), (x0 + .35, top_ + .3), (22, yy - .3)], 1.2, "metal", R).stroke([(x0 + .7, y1), (x0 + .7, top_), (22, yy - .75)], .35, "metal", T)
        for y0 in range(int(top_) + 5, int(y1), 6):
            c.stroke([(x0 - 1, y0), (x0 + 1.3, y0)], .6, "metal", L)
    return c


def grain_yard(stage):
    c = Works(stage, 32, 71, 74.75)
    if stage == 2:
        c.b(0, 26, 0, .5, 0, 0, None, None, Wall("base", T)).b(25.5, 26, 0, 26, 0, 0, None, None, Wall("base", T)).b(3, 26, 25.5, 26, 0, 0, None, None, Wall("base", T))
        return c
    face = Wall("alt").r(0, 99, 1, 3.25, "wood").r(0, 99, 3, 3.25, "wood", T).r(0, 99, 0, .25, "base").e(4, 26, 4, .25, 0, 4, "alt", "other")
    back = Wall("alt").e(4, 26, 4, .25, 0, 4, "alt", "other").r(0, 99, 0, .5, "alt", "other")
    c.b(0 if not stage else 0, 26, 25, 26, 0, 4.25, back, "alt", Wall("alt", T)).b(25, 26, 0, 26, 0, 4.25, "alt", back, Wall("alt", T))
    if not stage:
        posts_fence(c, (0, 16.5), (16.5, 16.5), 4, 4)
        melt(c, FOOD, (196, 1), (16, 52, 22, 12), 1.3)
    c.b(0, 26, 0, 1, 0, 4.25, face, "alt", Wall("alt", T))
    if not stage:
        posts_fence(c, (0, 16.5), (0, 26), 2, 4)
        posts_fence(c, (0, 0), (0, 9), 2, 4)
    return c


FOODPROCESSINGPLANT = [kitchen_hall, packing, silo, grain_yard]


# --- paper mill ---
def office(stage):
    """Entrance building: a low wing under a sloping roof, a brick storey on top of the rest."""
    c = Works(stage, 22, 80.5, 83.75)
    P, Q = 22, 38
    if stage == 2:
        return c.floor(0, P, 0, Q)

    def slits(f, u0, n, z0, z1, mat="alt"):
        for k in range(n):
            f.win(u0 + 2 * k, u0 + 2 * k + 1.75, z0, z1, 1, 2, "pale", False, mat, deep=.5)
        return f.r(u0 - .5, u0 + 2 * n + .25, z0 - .25, z0 + .25, mat, T)
    left = slits(slits(Wall("alt").r(0, 99, 0, .5, "alt", "other"), 2, 5, 1.5, 6.5), 16, 2, 1.5, 6.5)
    right = Wall("alt").r(0, 99, 0, .5, "alt", "other").r(16, 99, 13.25, 14, "alt", T).r(16, 99, 13, 13.25, "alt", "other")
    for u in (18, 24, 30, 34):
        right.win(u, u + 3.25, 6.25, 11.25, 2, 2, "pale", True, deep=.75, sill=.75, wide=.25)
    for u, uu, n in ((15.75, 18, 2), (19.75, 22, 2), (27, 37, 6)):
        right.r(u - .25, uu, 0, 4.5, "alt", T).r(uu, uu + .75, 0, 4.25, "alt", "other").r(u, uu, 0, 4.25, "metal")
        right.e(u + (uu - u) / n, uu - .1, (uu - u) / n, .25, 0, 4.25, "metal", L).r(u, uu, 4, 4.25, "metal", L)
        if n > 2:
            right.e(u, uu, .5, .25, 3, 3.25, "metal", T)
    front = [(0, 0), (15.5, 7), (15.51, 7), (Q, 7)]
    if stage:
        c.floor(0, P, 0, Q)
        c.b(0, P, Q - .25, Q, 0, 14.5, Wall("alt").r(0, 99, 13.75, 14.5, "alt", T), None, None)
        return c.shell(0, P, 0, Q, 7.5, left, right, gr=front, inner=(Wall("alt"), right), floor=False)
    c.b(0, P, 0, Q, 0, 8, left, None, None).b(0, .25, 0, Q, 0, 16, None, sloped_to(right, front, 7.5), None)
    c.b(0, P, 16, Q, 14, 14, None, None, Wall("roof", T))
    c.felt(0, P, 16, Q, 14, "q")
    c.rim_(0, P, 34, Q, 14, 15, 1, "alt")
    m = MATS["roof"]

    def cover(p, q):
        out = np.full(p.shape, m[L])
        out[(p < -.4) | (q < -.4)] = m[R]
        return out
    c.surface(-.6, P + .4, -.6, 16.5, lambda p, q: 7.75 + (q + .6) * .46, cover, tint=c.texture("p", 16.5, -.6, -.6, 17, "tin", [(-.6, -.3)]))
    # The brick storey.
    c.layer()
    side, end = Wall("main").r(0, 99, 24.25, 24.75, "main", T), Wall("main").r(0, 99, 24.25, 24.75, "main", T)
    for f in (side, end):
        f.r(0, 99, 15, 15.25, "main", "other").r(0, 99, 23.5, 23.75, "main", "other")
    for u in (1.5, 6.5, 11.5, 16.5):
        side.win(u, u + 3.75, 16.25, 22, 2, 2, "pale", True, "main", deep=.75, sill=.75, wide=.25)
    for u in (1.5, 7.5, 13.5):
        end.win(u, u + 3.75, 15.25, 21, 2, 2, "pale", True, "main", deep=.75, sill=.75, wide=.25)
    c.body(-.25, P - .25, 16.75, 34.5, 14.5, 24.75, side, end, "main", Wall("roof", T), 1, .75, floor=False)
    c.felt(.75, P - 1.25, 17.75, 33.5, 24, "q", seed=3)
    return c


def sloped_to(face, points, z0):
    """A wall cut off along [(u, height above z0), ...]."""
    us, hs = zip(*points)
    return lambda u, z, tone: np.where(z / 4 < z0 + np.interp((u + .5) / 4, us, hs), face(u, z, tone), -1)


def mill(machine):
    """The paper hall. In the second version its long wall is open and shows the rollers."""
    def make(stage):
        c = Works(stage, 25, 77.5, 83.75)
        if stage == 2 or stage and machine:
            return c.floor(0, 14, 0, 14).floor(-8.5, 0, 5.5, 13.5)
        left, right = Wall("alt").r(0, 99, 0, .5, "alt", "other"), Wall("alt").r(0, 99, 0, .5, "alt", "other")
        if machine:
            left.r(2, 12, 2, 21.5, None)
        else:
            for z in (5, 15):
                for k in range(5):
                    left.win(4 + 2 * k, 5.75 + 2 * k, z, z + 6, 1, 3, "pale", False, deep=.5)
                left.r(3.5, 14, z - .25, z + .25, "alt", T)
        for z in (3.75, 13.75):
            right.win(1, 5, z, z + 6.25, 2, 3, "pale", True, deep=.75, sill=1, wide=.25)
        profile = [(-.8, 22), (8, 29.5), (14.8, 24)]
        gable = [(0, 0), (8, 6.75), (14, 2)]
        if stage:
            c.floor(0, 14, 0, 14).floor(-8.5, 0, 5.5, 13.5)
            return c.shell(0, 14, 0, 14, 22.5, left, right, gr=gable, inner=(left, right), floor=False)
        if machine:
            c.floor(0, 14, 0, 14).b(13.75, 14, 0, 14, 0, 22, None, Wall("alt").win(3, 7, 8, 14, 2, 2, "pale", True), None)
            press(c)
            c.layer()
        c.b(0, 14, 0, .25, 0, 22.5, left, None, None).b(0, .25, 0, 14, 0, 30, None, sloped_to(right, gable, 22.5), None)
        slopes(c, profile, -.7, 14.4, "p", gap=0)
        # The annex in front.
        c.layer()
        side = Wall("alt").r(0, 99, 0, .5, "alt", "other").win(1, 5, 2, 7.75, 2, 3, "pale", True, deep=.75, sill=1, wide=.25)
        c.b(-8.25, 0, 5.75, 6, 0, 12, Wall("alt").r(0, 99, 0, .5, "alt", "other"), None, None)
        c.b(-8.25, -8, 5.75, 14, 0, 19, None, sloped_to(side, [(0, 0), (5.25, 5.5), (8.25, 3)], 11.5), None)
        return slopes(c, [(5, 11), (11, 17.75), (14.8, 14.5)], -9, -.1, "p")
    return make


def press(c):
    """Two pairs of rollers in a red frame, wet paper round them."""
    c.layer()
    m, w = MATS["metal"], MATS["wood"]
    c.poly([(13.2, 49.5), (23, 54.5), (23, 73), (13.2, 71)], "metal", L)
    c.poly([(13.8, 57), (18, 59), (18, 64), (13.8, 63)], "glass", R).poly([(18, 59.5), (23, 60.5), (23, 63.5), (18, 63)], "alt", R)
    c.stroke([(14.3, 50), (14.3, 71)], 1, "metal", R).stroke([(13.9, 50), (13.9, 71)], .3, "metal", T)
    x, y = (c.px + .5) / 4, (c.py + .5) / 4
    for cx, cy in ((17.6, 55.2), (18, 67.4)):
        d, a = np.hypot(x - cx, y - cy), np.degrees(np.arctan2(y - cy, x - cx)) % 360
        c._put(d < 4.4, np.float64(0), np.full(d.shape, m[L]))
        c._put((d < 4.4) & (d > 4), np.float64(0), np.full(d.shape, m[R]))
        for r0, r1, rgb in ((2.6, 3.7, (72, 100, 144)), (2.9, 3.4, (100, 132, 168))):
            c.dye((d > r0) & (d < r1) & ((a > 215) | (a < 145)), rgb)
        c.dye((d > 2.75) & (d < 3.6) & (a > 50) & (a < 105), (216, 244, 252))
        c._put(d < 1.8, np.float64(0), np.where(d < .7, m[T], np.where(y - cy < (x - cx) * .5, m[R], m[L])))
    for x0, y0, y1 in ((21.6, 53.5, 58.5), (22.4, 65.5, 70.5)):
        c.stroke([(x0, y0), (x0, y1)], 1.1, "wood", R).stroke([(x0 + .35, y0), (x0 + .35, y1)], .3, "wood", T)
    c.stroke([(18.5, 63.4), (21.6, 62.2), (22.6, 65.5)], .9, "wood", R).stroke([(18.5, 63.1), (21.6, 61.9)], .3, "wood", T)
    c.stroke([(21, 52.5), (21, 73)], .5, "metal", R)
    return c


def brick_stack(c, x, y, a, b, h, brick):
    """A square chimney whose upper part is brick with blue courses. x, y: where its lowest corner is seen."""
    p, q = c.on(x, y)
    f = Wall("alt").r(0, 99, brick, 99, "main").r(0, 99, brick - .25, brick, "alt", "other")
    for z in range(int(brick), int(h), 12):
        f.r(0, 99, z, z + .25, "main", "other")
    for k in range(4):
        f.r(0, 99, brick + 2 + k * 3, brick + 3.25 + k * 3, "wood").r(0, 99, brick + 3 + k * 3, brick + 3.25 + k * 3, "wood", T)
    f.r(0, 99, h - 2, h - 1.75, "main", "other").r(0, 99, h - .5, h, "main", T).e(4, 99, 99, .25, 0, brick, "alt", "other")
    for z in range(8, int(brick), 8):
        f.r(0, 99, z, z + .25, "alt", "other")
    c.layer().b(p, p + a, q, q + b, 0, h, f, f, None)
    c.b(p + .75, p + a - .75, q + .75, q + b - .75, h - 3, h - 3, None, None, Wall("base", T))
    return c.b(p + a - 1, p + a - .9, q, q + b, h - 3, h, None, "main", None).b(p, p + a, q + b - 1, q + b - .9, h - 3, h, "main", None, None).rim_(p, p + a, q, q + b, h - .25, h, 1, "main")


def pump_house(c, x, y, stage):
    d = Works(stage, x, y, 83.75)
    left, right = Wall("alt").r(0, 99, 0, .5, "alt", "other"), Wall("alt").r(0, 99, 0, .5, "alt", "other")
    for u, w in ((2, 2), (6, 2), (10, 3)):
        right.win(u, u + w, 4.75, 8, 1 + (w > 2), 1, "pale", False, deep=.75, sill=.5, wide=.25)
    left_, back = sloped(left, 8.5, 12, 6), sloped(Wall("alt"), 8.5, 12, 6)
    d.b(5.75, 6, 0, 14, 0, 12, None, Wall("alt").r(0, 99, 11.25, 12, "alt", T), None).b(0, 6, 13.75, 14, 0, 12, back, None, None)
    d.b(0, 6, 0, .25, 0, 12, left_, None, None).b(0, .25, 0, 14, 0, 8.5, None, right, None)
    if stage:
        for q0 in (0, 13.75):
            d.b(0, 6, q0, q0 + .1, 7.5, 12, lambda u, z, t: np.where((z / 4 < 8.5 + u / 4 / 6 * 3.5) & (z / 4 > 7.75 + u / 4 / 6 * 3.5), MATS["alt"][T], -1), None, None)
        d.b(0, .25, 0, 14, 8, 8.5, None, Wall("alt", T).r(2, 4, 0, 99, None).r(6, 8, 0, 99, None).r(10, 13, 0, 99, None), None)
    else:
        m = MATS["roof"]

        def cover(p, q):
            out = np.full(p.shape, m[R])
            out[(p > 6.2) | (q < -.35) | (p < -.4)] = m[T]
            return out
        d.surface(-.7, 6.6, -.6, 14.6, lambda p, q: 8.25 + (p + .7) * .6, cover, tint=d.texture("q", 6.6, -.6, -.7, 7, "tin", [(-.6, -.3)]))
        d.b(-.75, -.7, -.6, 14.6, 7.5, 8.25, None, Wall("roof", L), None)
    ok = d.code != 0
    c.over[ok] = 0
    c.code[ok] = d.code[ok]
    c.z[ok] = d.z[ok]
    return c


PAPER = "industries/arctic/64/papermill"


def yard_gate(c, q0=10, q1=19):
    """A red frame over the way in."""
    for q in (q1 - 1, q0):
        c.b(0, 1, q, q + 1, 0, 8.5, "metal")
    c.b(0, 1, q0, q1, 8, 9, "metal").b(.4, .6, q0, q1, 6.75, 7.1, "metal")
    c.pipe([(.5, q0 + .8, 6.5), (.5, q0 + 2.2, 8)], .25).pipe([(.5, q1 - .8, 6.5), (.5, q1 - 2.2, 8)], .25)
    return c


def paper_yard(rolls):
    """Two chimneys, a small house, a walled yard with or without reels of paper."""
    def make(stage):
        if stage and (rolls or stage == 2):
            return None
        c = Works(stage, 32, 82.5, 83.75)
        P, Q = 26, 32
        brick_stack(c, 9, 67.5, 6, 6, 56.75, 44)
        brick_stack(c, 19.75, 63, 5, 5, 33.75, 20.5)
        if stage:
            pump_house(c, 20, 70, stage)
            c.layer()
            edge = Wall("base", T)
            return c.b(0, P, 0, .5, 0, 0, None, None, edge).b(P - .5, P, 0, 3, 0, 0, None, None, edge).b(3, P - 14, Q - .5, Q, 0, 0, None, None, edge).b(0, 14, Q - .5, Q, 0, 0, None, None, edge).b(0, .5, 0, 9, 0, 0, None, None, edge).b(0, .5, 20, Q, 0, 0, None, None, edge)
        wall = Wall("alt").r(0, 99, 0, .5, "alt", "other").e(4, 32, 4, .25, 0, 3.5, "alt", "other").r(0, 99, 3.25, 3.5, "alt", "other")
        t = Wall("alt", T)
        c.layer().b(P - 1.5, P, 0, Q, 0, 4, None, wall, t).b(0, P, Q - 1.5, Q, 0, 4, wall, "alt", t)
        pump_house(c, 20, 70, stage)
        c.layer()
        if rolls:
            reels(c)
        c.layer()
        c.b(0, 1.5, 19.5, Q, 0, 4, "alt", wall, t)
        yard_gate(c, 10.5, 19.5)
        c.b(0, 1.5, 0, 10.5, 0, 4, None, wall, t).b(0, P, 0, 1.5, 0, 4, wall, None, t)
        return c
    return make


def reels(c):
    """White reels standing on end, painted: the paper white is no material of upstream's shapes."""
    x, y = (c.px + .5) / 4, (c.py + .5) / 4
    ramp = [(-.75, 168), (-.35, 184), (-.05, 200), (.35, 216), (.72, 232), (2, 252)]
    for cx, cy in ((39, 58.9), (36.9, 62.9), (38.9, 66.9), (30, 65.9), (31.9, 70.9)):
        u = (x - cx) / 3.95
        d = np.hypot(u, (y - cy) / 1.9)
        foot = cy + 5 + 1.9 * np.sqrt(np.clip(1 - u ** 2, 0, 1))
        body = (np.abs(u) < 1) & (y > cy) & (y < foot)
        c._put(body | (d < 1), np.float64(0), np.full(x.shape, MATS["alt"][T]))
        low = -9
        for hi, v in ramp:
            c.dye(body & (u >= low) & (u < hi), (v, v, v))
            low = hi
        c.dye(body & (foot - y < .5), (168, 168, 168))
        c.dye(d < 1, (232, 232, 232)).dye((d < 1) & (d > .88), (252, 252, 252)).dye((d < .7) & (d > .58), (216, 216, 216)).dye((d < .45) & (d > .36), (216, 216, 216))
        c.dye(d < .24, (132, 132, 132))
        c.layer()
    return c


def fenced_yard(stacked):
    def make(stage):
        if stage == 2 or stage and stacked:
            return None
        c = Works(stage, 31.5, 81, 83.75)
        P, Q = 28.5, 31
        spots = [(k, 0) for k in np.arange(0, 28.6, 4)], [(0, k) for k in (4, 8)], [(0, k) for k in (23, 27, 30)], [(k, Q - 1) for k in np.arange(0, 28.6, 4)], [(P - .5, k) for k in (4, 26)]
        if stage:
            for row in spots:
                for p, q in row:
                    c.b(p, p + 1, q, q + 1, 0, 0, None, None, Wall("base", T))
            return pump_house(c, 12, 68, stage)
        posts_fence(c, (0, Q - 1), (P, Q - 1), 7, 3.25, "metal", .6)
        posts_fence(c, (P - .5, 0), (P - .5, Q), 7, 3.25, "metal", .6)
        c.layer()
        pump_house(c, 12, 68, stage)
        c.layer()
        if stacked:
            ends = [(52.6, 67), (48.8, 69), (45.2, 71), (41.6, 72.9), (54, 65.6), (50.6, 65.8), (47, 67.5), (43.4, 69.3), (48.8, 62.6), (45.2, 64.4), (36, 76)]
            for x, y in ends:
                p, q = c.on(x, y, 0)
                c.layer().log(p, q, 0, 17.5, 1.95, "main", "main")
        c.layer()
        posts_fence(c, (0, 19), (0, Q), 3, 3.25, "metal", .6)
        yard_gate(c, 10.5, 19.5)
        posts_fence(c, (0, 0), (0, 10.5), 3, 3.25, "metal", .6)
        return posts_fence(c, (0, 0), (P, 0), 7, 3.25, "metal", .6)
    return make


def canopy(stage):
    """A loading platform on red posts, half of it under a dark roof."""
    if stage:
        return None
    c = Works(stage, 43.5, 74, 83.75)
    P = 26.5
    c.b(.5, 1.75, 13.5, 14.75, 0, 11, "metal").b(P - 2, P - .75, 13.5, 14.75, 0, 11, "metal")
    for p, q in ((P - 2.5, .25), (12, .25), (.25, 6.5), (1.75, .25)):
        c.b(p, p + 1.25, q, q + 1.25, 0, 4.5, "metal")
    side = Wall("alt").r(0, 99, 4, 4.5, "alt", "other").r(0, 99, 7.25, 7.5, "alt", "other").e(3, 27, 3, .25, 4.5, 7.25, "alt", "other").r(0, 99, 7.5, 8, "alt", T)
    c.b(0, P, 0, 8.5, 4, 8, side, side, Wall("alt", T).e(0, 1, 9, 1, 0, 1, "alt"))
    for q in (2, 4, 6):
        c.b(0, P, q, q + .25, 8, 8, None, None, Wall("alt", R))
    m, t = MATS["roof"], MATS["metal"]

    def cover(p, q):
        out = np.full(p.shape, m[L])
        out[q > 16.4] = m[R]
        out[(q < 8.8) | (p < .5)] = t[R]
        out[(q > 8.6) & (q < 8.8)] = t[T]
        return out
    c.b(0, P, 8.2, 8.25, 7.5, 8.5, Wall("metal"), None, None)
    return c.surface(0, P, 8.25, 16.75, lambda p, q: 8.5 + (q - 8.25) * .52, cover, tint=c.texture("p", 16.75, 0, 8.8, 17, "tin", [(0, .5)]))


PAPERMILL = [office, mill(False), mill(True), paper_yard(False), paper_yard(True), fenced_yard(False), fenced_yard(True), canopy]


# --- printing works ---
def printing_works(stage):
    c = Works(stage, 40, 87.5, 100.75, 128)
    P, Q = 40, 43
    if stage == 2:
        c.floor(9, P, 0, Q).floor(0, 9, 0, 1.5).floor(0, 9, 9, 17).floor(0, 9, 26.5, Q)
        p, q = c.on(96, 83.5)
        return c.floor(p, p + 8, q, q + 16)
    edge = [(0, 22), (7.5, 28), (19, 21.5), (27.5, 27.5), (P, 21)]
    us, zs = zip(*edge)

    def wall(face, top):
        """Finished as it is, unfinished with empty windows and a light upper edge."""
        face = face.open() if stage else face

        def f(u, z, tone):
            t = np.interp((u + .5) / 4, *zip(*top)) if isinstance(top, list) else np.full(u.shape, float(top))
            out = np.where(z / 4 < t, face(u, z, tone), -1)
            return np.where((out >= 0) & (z / 4 > t - .75), MATS["alt"][T], out) if stage else out
        return f

    def bays(n, first=3, step=4., posts=True, base=0.):
        f = Wall("alt").r(0, 99, 0, .5, "alt", "other")
        for k in range(n):
            u = first + step * k
            f.win(u - 1.25, u + 1, 4, 11, 1, 3, "pale", False, deep=.75, sill=.5, wide=.25)
        return f

    def broad(f, u0, u1, z0, z1, n):
        f.r(u0, u1, z0, z1, "wood").r(u0, u1, z0, z0 + .5, "wood", T).r(u0, u1, z1 - .25, z1, "wood", "other").r(u0, u1, z0 - .25, z0, "alt", "other")
        w = (u1 - u0 - .5) / n
        for k in range(n):
            f.glass(u0 + .5 + k * w, u0 + (k + 1) * w, z0 + .75, z1 - .5, 2, 2, "wood", False)
        return f
    left = broad(broad(bays(10, 2.5), 3, 17.5, 14, 18.5, 3), 23, 37.5, 14, 18.5, 3)
    front = Wall("alt").r(0, 99, 0, .5, "alt", "other").r(2, 9, 0, 11.5, None).r(1.75, 9, 11.5, 12, "alt", T)
    for u in (11, 15):
        front.win(u - .75, u + 1.25, 4, 11, 1, 3, "pale", False, deep=.75, sill=.5, wide=.25)
    broad(broad(front, 2, 8.75, 14, 18.5, 2), 10, 16.75, 14, 18.5, 2)
    rear = Wall("alt").r(0, 99, 0, .5, "alt", "other")
    for u in (2, 6, 10, 14):
        rear.win(u - .25, u + 1.75, 4, 11, 1, 3, "pale", False, deep=.75, sill=.5, wide=.25)
    broad(broad(rear, 1.75, 5.5, 14, 18.5, 1), 7, 13.75, 14, 18.5, 2)
    if not stage:
        for x, y, top in ((52, 45, 15), (68, 60, .2), (80, 62, 21), (85, 58, 14)):
            brick_round(c, x, y, top)
        c.layer()
    # The main hall, its two naves and the court cut into the front one.
    if stage:
        inner = broad(Wall("alt"), 3, 40, 14.5, 19, 5)
        c.floor(9, P, 0, Q).floor(0, 9, 0, 1.5).floor(0, 9, 9, 17).floor(0, 9, 26.5, Q)
        c.b(P - .25, P, 0, Q, 0, 21, None, wall(inner, 21), None).b(0, P, Q - .25, Q, 0, 28, wall(left, edge), None, None)
    c.b(0, 9, 9, 9.25, 0, 11.75, wall(Wall("alt"), 11.75), None, None)
    c.b(0, P, 0, .25, 0, 29, wall(left, edge), None, None)
    c.b(0, .25, 0, 17, 0, 22, None, wall(front, 22), None)
    if stage:
        c.b(0, .25, 26.5, Q, 0, 22, None, wall(rear, 22), None)
    else:
        court = Wall("alt").r(0, 99, 0, .5, "alt", "other")
        broad(court, 3, 9, 14, 19, 1)
        c.b(7.5, 7.75, 17, 27, 0, 28.75, None, court, None)
        gate = Wall("alt").r(0, 99, 0, .5, "alt", "other").r(1, 9, 0, 11, "wood", "other").r(.75, 9, 11, 11.5, "alt", T)
        for z in np.arange(0, 11, 2.75):
            gate.r(1, 9, z + .25, z + 1.75, "main").r(1, 9, z + 1.5, z + 1.75, "main", T)
        broad(gate, 1.5, 7.5, 14, 19.5, 2)
        c.b(0, 8, 26.5, 26.75, 0, 29, wall(gate, [(0, 22), (7.5, 28), (8, 27.7)]), None, None)
        c.b(0, .25, 26.5, Q, 0, 22, None, wall(rear, 22), None)
        roof, trim = MATS["roof"], MATS["metal"]

        def cover(p, q):
            up = (p < us[1]) | (p > us[2]) & (p < us[3])
            out = np.where(up, roof[R], roof[L])
            k = (q + .5) % 5.8
            out[k < .8] = roof[T]
            out[(k > .8) & (k < 1.4)] = np.where(up, roof[L], 310)[(k > .8) & (k < 1.4)]
            out[(np.abs(p - us[1]) < .4) | (np.abs(p - us[3]) < .4)] = roof[T]
            out[(q < -.1) | (q > Q - .1) | (p < .1) | (p > P)] = trim[R]
            out[(q < -.4) | (p < -.4)] = trim[T]
            gutter = np.abs(p - us[2]) < .7
            out[gutter] = np.where(np.abs(p - us[2]) < .35, roof[T], trim[R])[gutter]
            cut = (q > 17) & (q < 26.4) & (p < us[1])
            out[((q > 16.4) & (q <= 17) | (q >= 26.4) & (q < 27)) & (p < us[1])] = trim[R]
            out[cut] = -1
            return out
        one, two = c.texture("q", us[1], -.5, .1, us[2] - .7, "panels"), c.texture("q", us[3], -.5, us[2] + .7, P, "panels", seed=4)

        def skin(p, q):
            out = battens((q + .5) % 5.8, np.where(p < us[2], one(p, q), two(p, q)))
            out[(np.abs(p - us[2]) < .7) | (q < -.1) | (q > Q - .1) | (p < .1) | (p > P) | (p < us[1]) & (q > 16.4) & (q < 27)] = 128
            return out
        c.surface(-.7, P + .6, -.6, Q + .5, lambda p, q: np.interp(p, us, zs) + .2 - np.maximum(-p, 0) * .8, cover, tint=skin)
        c.b(-.75, -.7, -.6, 17, 20.9, 21.7, None, Wall("metal", L), None).b(-.75, -.7, 26.4, Q + .5, 20.9, 21.7, None, Wall("metal", L), None)
    for k in range(10):  # red posts along the walls
        c.b(4 * k + 3.75, 4 * k + 4.5, -.75, 0, 0, 11.5, "metal")
    for q in (9, 13, 16.5, 26.5, 30.5, 34.5):
        c.b(-.75, 0, q, q + .75, 0, 11.5, "metal")
    # The hall on stilts, and the tower before it.
    d = Works(stage, 91, 80.5, 100.75, 128)
    d.b(11.5, 13.5, 0, 2, 0, 16, "alt").b(11.5, 13.5, 28, 30, 0, 16, "alt")
    for a, b, z0, z1 in ((2, 11.5, 0, 14.5), (11.5, 2, 0, 14.5), (2, 11.5, 14.5, 14.5)):
        d.pipe([(a, 1, z0), (b, 1, z1)], .5)
    for k in range(6):
        a, b = 2 + k * 4.33, 2 + (k + 1) * 4.33
        for u, z0, v, z1 in ((a, 0, b, 14.5), (a, 14.5, b, 0), (a, 0, a, 14.5), (a, 14.5, b, 14.5)):
            for p in (13, .75):
                d.pipe([(p, u, z0), (p, v, z1)], .5 if p < 1 else .35)
    ribbed = Wall("main").e(0, 99, 2, 1, 0, 99, "main", "other").e(1, 99, 2, .25, 0, 99, "main", T)
    d.b(0, 2, 0, 2, 0, 15, "alt").b(0, 2, 28, 30, 0, 15, "alt")
    d.b(0, 13.5, 0, .25, 15, 26, hump_face(ribbed, [(0, 13.5)], 20.5, 4), None, None)
    d.b(0, .25, 0, 30, 14.75, 20.75, None, ribbed, None).b(-.05, 0, 0, 30, 14.75, 15.25, None, Wall("main", L), None)
    humps(d, [(-.3, 13.8)], -.5, 30.5, 20.5, 4, "q")
    p, q = d.on(96, 83.5)
    if stage:
        d.floor(p, p + 8, q, q + 16)
    else:
        d.layer()
        side = Wall("alt").r(0, 99, 0, .5, "alt", "other")
        broad(broad(side, 1.5, 6.5, 6.5, 12, 1), 1.5, 6.5, 14.5, 20, 1)
        face = Wall("alt").r(0, 99, 0, .5, "alt", "other").r(0, 99, 12, 12.25, "alt", "other")
        broad(broad(face, 5, 11.5, 18.5, 24, 2), 2.75, 14, 2, 9.5, 3)
        d.body(p, p + 8, q, q + 16, 0, 26.5, side, face, roof=Wall("alt", T), rim=.75, drop=.5, floor=False)
        roof_light(d, p + 1.25, p + 6, q + 3, q + 12.5, 27, 30.5, "glass")
        for u in (2, 8, 14):
            d.b(p - .75, p, q + u, q + u + .75, 0, 11, "metal")
    ok = d.code != 0
    c.over[ok] = 0
    c.code[ok] = d.code[ok]
    if stage:
        return c
    c.layer()
    for k in range(11):  # bollards round the lawn
        bollard(c, 42.5 + 2 * k, 90 + k)
    for x in (*range(64, 67, 2), *range(75, 96, 2), *range(113, 128, 2)):
        bollard(c, x + .5, 100 - (x - 62) / 2)
    return bollard(c, 73.5, 93.5)


def bollard(c, x, y):
    c.poly([(x - .5, y - 3), (x, y - 3.25), (x, y), (x - .5, y - .25)], "metal", L).poly([(x, y - 3.25), (x + .5, y - 3), (x + .5, y - .25), (x, y)], "metal", R)
    return c.poly([(x - .5, y - 3), (x, y - 3.3), (x + .5, y - 3), (x, y - 2.7)], "metal", T)


def brick_round(c, x, y, top, r=3.):
    p, q = c.on(x, y - r / 2)
    h = y - r - top
    f = Wall("main").r(-99, 99, h - 1.25, h, "main", T).r(-99, 99, h - 1.5, h - 1.25, "main", L)
    for z in np.arange(h - 7, 0, -6):
        f.r(-99, 99, z, z + .25, "main", L)
    c.layer().round(p, q, r, 0, h, f, None, ramp=(-.3, .35))
    return c.ring(p, q, r, h, "main", T, .6).hole(p, q, r - .6, h, "main", L)


PRINTINGWORKS = [printing_works]
