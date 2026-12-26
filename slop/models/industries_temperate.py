"""Industries of the temperate climate. Units are pixels of the 1x sprite."""
import numpy as np
from housekit import L, MATS, R, T, House, Wall, px  # noqa: F401
from workskit import Shed, Works, boards, flow, grille, hump_face, humps, melt, ribs  # noqa: F401

NOTHING = Wall(None), Wall(None)


# --- power station ---
def cooling_tower(stage):
    c = Works(stage, 32, 64, 74.75)
    p, q = c.on(31.5, 53.25)

    def legs(u, z, tone):
        """Slanting columns two by two, falling water behind them."""
        v, w = u / 4, z / 4
        out = np.where((np.floor(v * 2) + np.floor(w * 2)) % 2 > 0, MATS["wood"][L if tone == L else R], 1)
        for s in (1, -1):
            d = (v + s * (w - 2) * .55) % 5.4
            out = np.where(d < 1.5, MATS["metal"][R], out)
            out = np.where(d < .6, MATS["metal"][L], out)
        return out
    if stage == 2:
        c.hole(p, q, 21.5, 0)
        a = np.arange(0, 360, 14.4)
        for k in a[np.argsort(-np.cos(np.radians(a)))]:
            x, y = 31.5 + 20.75 * np.sin(np.radians(k)), 53.25 - 10.4 * np.cos(np.radians(k))
            u, v = c.on(x, y)
            for s in (-.8, .8):
                c.pipe([(u, v, 0), (*c.on(x + s, y), 4)], .5)
        return c
    shape = [(0, 21.5), (4, 21.5), (6, 20.4), (8, 19.5), (10, 18.7), (13, 17.6), (17, 16.5), (22, 15.5), (28, 14.7), (32, 14.5), (35, 15), (37, 16.2)]
    top = 15 if stage else 37
    c.hole(p, q, 21, 0)
    c.round(p, q, 21.2, 0, 4, legs, None, ramp=(-.45, None))
    zs, rs = zip(*shape)
    c.turned(p, q, [(4, 21.5)] + [s for s in shape if 4 < s[0] < top] + [(top, np.interp(top, zs, rs))], "alt", None, ramp=(-2, None))
    r = np.interp(top, zs, rs)
    c.ring(p, q, r, top, "alt", T, .9).hole(p, q, r - .9, top, "main", L)
    if not stage:
        c.round(p, q, 16.5, 36, 37.5, "alt", None, ramp=(-2, None))
        c.ring(p, q, 16.5, 37.5, "alt", T, .9).hole(p, q, 15.6, 37.5, "main", L)
    return c


def boiler_house(stage):
    if stage == 2:
        return None
    c = Works(stage, 14, 67, 74.75)
    low, high = Wall("alt"), Wall("alt")
    low.r(3, 4.75, 3, 3.5, "alt", T).r(4, 4.75, 3.5, 11.5, "alt", "other").glass(3, 4, 3.5, 11.5, 1, 4, None)
    low_left = Wall("alt").r(0, 99, 0, 1, "alt", "other")
    for z, zz in ((2, 3),):
        high.r(0, 99, z, zz, "main").r(0, 99, zz - .25, zz, "main", T)
    for u in range(3, 22, 4):
        high.r(u, u + 2, 7.5, 8, "alt", T).r(u + 1.25, u + 2, 8, 15, "alt", "other").glass(u, u + 1.25, 8, 15, 1, 6, None)
        for z in (9.75, 11.5, 13.25):
            high.r(u, u + 1.25, z, z + .25, "alt")
    left = Wall("alt")
    for f in (high, left):
        f.r(0, 99, 17, 18, "alt", T).r(0, 99, 18, 21, "main").r(0, 99, 18, 18.25, "main", L).r(0, 99, 21, 22, "alt", T).r(0, 99, 21, 21.25, "alt")
        if stage:
            f.r(0, 99, 22, 22.5, "alt")
    c.shell(0, 14, 0, 13.5, 17, low_left, low, inner=(Wall("alt"), Wall("alt")), floor=False)
    c.shell(-.5, 14.5, 13.5, 36, 22, left, high, inner=(Wall("alt"), high), floor=False)
    if stage:
        c.floor(.5, 13.5, .5, 13.5, 0).floor(0, 14, 14, 35.5, 0)
    else:
        c.low_roof(-.25, 14.25, -.25, 13.5, 17, 1.25)
        c.low_roof(-1, 15, 13, 36.5, 22, 1.25, seams=(19, 27))
        for k in (16, 23, 31):  # roof lights
            c.b(5, 9, k, k + 1.5, 23, 23.75, "alt", "same", "glass")
        c.felt(.5, 13.5, .5, 13, 18.25).felt(0, 14, 14, 35.5, 23.25, "p", 4.3, seed=1)
        c.aircon(4, 4, 18, 2)
    # The chimney with its ladder, in front of the corner.
    p, q = c.on(24.5, 65.25)
    c.layer()
    c.round(p, q, 5.5, 0, 42, "alt", None, ramp=(-.75, .05))
    x, y = c.px / 4, (c.fy + 0 - c.py) / 4
    foot = 65.25 + 2.75 * np.sqrt(np.clip(1 - ((c.px + .5) / 4 - 24.5) ** 2 / 5.5 ** 2, 0, 1))
    z = foot - (c.py + .5) / 4
    run = (x >= 25) & (x < 26.25) & (z >= 1) & (z < 41.5)
    m = MATS["metal"]
    code = np.full(x.shape, m[L])
    code = np.where((z * 4 % 3).astype(int) == 0, m[R], code)
    code = np.where((x < 25.25) | (x >= 26), m[R], code)
    code = np.where((x >= 26), m[T], code)
    code = np.where((z % 4) < .75, MATS["alt"][T], code)
    c._put(run, z * 4 + 1, code)
    for k in (14, 28):  # iron bands
        c.round(p, q, 5.6, k, k + .5, "alt", None, ramp=(2, None))
    if stage:
        c.ring(p, q, 5.5, 42, "alt", T, .75).hole(p, q, 4.75, 42, "alt", L)
        return c
    c.round(p, q, 5.75, 42, 51, "metal", None, ramp=(-.5, .0))
    c.round(p, q, 5.75, 42, 42.5, "metal", None, ramp=(2, None)).round(p, q, 5.75, 50, 51, "metal", None, ramp=(-2, -1))
    c.ring(p, q, 5.75, 51, "metal", T, .75).hole(p, q, 5, 51, "metal", L)
    c.round(p, q, 3.5, 49, 55.5, "metal", None, ramp=(-.3, .3))
    c.ring(p, q, 3.5, 55.5, "metal", T, .75).hole(p, q, 2.75, 55.5, "metal", L)
    return c


def switch_house(stage):
    """Bus ducts on the walls, pipes over the roof, insulators at the front."""
    if stage == 2:
        return None
    c = Works(stage, 30, 71, 74.75)
    back = ribs(Wall("alt"), 1, 12, 2, 4, 13, w=1)
    for u in range(1, 12, 2):
        back.r(u, u + .25, 4, 13, "base")
    door = Wall("alt")
    if stage:
        door.r(6, 11, 0, 7, "base").r(5.5, 6, 0, 7.5, "alt", T).r(5.5, 11.5, 7, 7.5, "alt", T)
    c.shell(13, 28, 10, 22, 14.5, door, back, inner=(Wall("alt"), back), floor=False)
    if stage:
        return c.floor(13.5, 27.5, 10.5, 21.5, 0)
    c.low_roof(12.75, 28.25, 9.75, 22.25, 14.5, 1.25).felt(14.25, 26.75, 11.25, 20.75, 15.75)
    c.aircon(18, 14, 15.75, 2)
    c.b(0, 9, 0, 16, 0, 14.5, "alt", "alt", None)
    c.low_roof(-.25, 9.25, -.25, 16.25, 14.5, 1.25).felt(1.25, 7.75, 1.25, 14.75, 15.75, seed=2)
    for wall, us, z0, z1 in ((10, (18.5, 21, 23.5), 1.5, 11.5), (0, (1.75, 4, 6.25), 2, 12.5)):
        for u in us:
            c.b(u, u + 1.75, wall - 1, wall, z0, z1, "wood", "same", Wall("wood", T))
            c.b(u - .25, u + 2, wall - 1.25, wall, z1 - 2, z1 - 1.5, "wood", "same", Wall("wood", T))
            c.b(u - .25, u + 2, wall - 1.25, wall, z0 + 2, z0 + 2.5, "wood", "same", Wall("wood", T))
    for q in (3.5, 8, 12.5):
        c.insulator(-1.75, q, 1.5, 14, 2.1)
        t = np.linspace(0, 1, 9)
        c.pipe([(-1.75 + 13.5 * s, q, 14.25 + 4.5 * np.sin(np.pi * min(s * 1.15 + .02, 1))) for s in t], .8, "wood")
    return c


def switch_yard(stage):
    """A frame of girders on insulators, bus bars above it, two small transformers below."""
    if stage:
        return None
    c = Works(stage, 32, 71, 74.75)
    P, Q = 18, 23
    for x, y, dp, dq, h in ((41, 57, 6, 4.5, 7), (28.5, 51, 5.5, 3, 8.5)):
        p, q = c.on(x, y)
        c.b(p, p + dp, q, q + dq, 0, h, Wall("sand").r(1, 2, 1.5, h - 1.5, "sand", R).r(2.5, 3.5, 1.5, h - 1.5, "sand", R), Wall("sand").r(1, dq - 1, 1.5, h - 1.5, "sand", L), Wall("sand", T))
        c.b(p - .25, p + dp + .25, q - .25, q + dq + .25, h, h + .5, "sand", "same", Wall("sand", T))
    low, high = 17.5, 28
    for p, q in [(P, Q)] + [(P, k) for k in (17, 11, 5)] + [(k, Q) for k in (12, 6)] + [(0, Q), (0, 18.5)] + [(k, 0) for k in (18, 12, 6, 0)]:
        c.insulator(p, q, 0, low, 2.4)
    for p, q in ((P, Q), (0, Q), (P, 0), (0, 0), (0, 11.5), (P, 11.5), (9, 0), (9, Q)):
        c.b(p - .6, p + .6, q - .6, q + .6, low, high + 1, "metal")
    for q in (Q, 11.5, 0):
        c.truss((0, q - .5, low), (P, q - .5, low), high - low, 1, 4, thin=.45)
    for p in (P, 9, 0):
        c.truss((p - .5, 0, low), (p - .5, Q, low), high - low, 1, 5, thin=.45)
    for q in (6, 17):
        c.truss((0, q - .5, high - 1), (P, q - .5, high - 1), 1.25, 1, 1, zigzag=False)
    # The far corner rises above the rest.
    for a, b in (((P, 4, high + 1), (P, Q, high + 1)), ((0, Q, high + 1), (P, Q, high + 1))):
        c.truss(a, b, 3.5, .8, 5, thin=.35)
    c.b(P - .6, P + .6, Q - .6, Q + .6, high, high + 4.5, "metal")
    c.layer()
    z = 31
    for x0, x1, y0, y1, yy in ((16, 41.5, 31, 23.5, 28), (24.5, 49.5, 36, 28.5, 33)):
        c.pipe([(*c.on(x, y, z), z) for x, y in ((x0, y0), (x0, y1 + 3.5), (x0 + .8, y1 + 1.5), (x0 + 3, y1), (x1 - 2, y1 + .2), (x1 - .6, y1 + 1.4), (x1, yy))], .85, "wood")
        for x, n in ((x0 + 8, 3.5), (x0 + 16, 3.5)):
            c.pipe([(*c.on(x, y1 + .7, z), z), (*c.on(x, y1 + n, z), z)], .4, "wood")
    return c


POWERSTATION = [cooling_tower, boiler_house, switch_house, switch_yard]


# --- sawmill ---
def slopes(c, profile, a0, a1, along="q", mat="roof", gap=0, tiles=0, skin=None):
    """A roof that runs along p or q; profile: [(across, z), ...] with the outer edges first and last. gap: joints down the
    slope. tiles: courses of pantiles, this far apart."""
    us, zs = zip(*profile)
    m = MATS[mat]

    def height(p, q):
        return np.interp(p if along == "q" else q, us, zs)

    def cover(p, q):
        v, w = (p, q) if along == "q" else (q, p)
        up = np.interp(v + .02, us, zs) >= np.interp(v - .02, us, zs)
        near, far = (m[R], m[L]) if along == "q" else (m[L], m[R])
        out = np.where(up, near, far)
        top = us[int(np.argmax(zs))]
        out[np.abs(v - top) < .3] = m[T]
        out[w < a0 + .3] = m[T]
        if gap:
            out[(w - a0) % gap < .25] = m[L] if near == m[R] else m[R]
        return out

    def tint(p, q):
        v, w = (p, q) if along == "q" else (q, p)
        top = us[int(np.argmax(zs))]
        k, n = (w - a0) % 1, np.where(v < top, v - us[0], us[-1] - v) % tiles
        out = np.where(k < .25, 72, np.where((k >= .5) & (k < .75), 176, -1))
        out[n < .3] = 56
        out[(n >= .3) & (n < .55) & (k >= .25)] = 200
        out[(np.abs(v - top) < .3) | (w < a0 + .3)] = -1
        if along == "p":  # the far slope is seen almost edge-on
            out[(v > top) & (k >= .25)] = -1
        return out
    box = (us[0], us[-1], a0, a1) if along == "q" else (a0, a1, us[0], us[-1])
    skin = skin or c.skin
    if not tiles and skin:
        tint = c.texture(along, us[int(np.argmax(zs))], a0, us[0], us[-1], skin, [(a0, a0 + .3)])
    return c.surface(*box, height, cover, tint=tint if tiles or skin else None)


def trusses(c, spots, profile, along="q", mat="metal", r=.45):
    """Roof timbers of a building in stage 1."""
    for a in spots:
        def at(v, z):
            return (v, a, z) if along == "q" else (a, v, z)
        (u0, z0), (u1, z1) = profile[0], profile[-1]
        top = max(profile, key=lambda v: v[1])
        base = min(z0, z1)
        c.pipe([at(*v) for v in profile], r, mat)
        c.pipe([at(u0, z0), at(u1, z1)], r, mat)
        c.pipe([at(*top), at(top[0], base + (top[0] - u0) / (u1 - u0) * (z1 - z0) + z0 - base)], r * .8, mat)
    return c


def saw_shed_a(stage):
    """Tall shed with a lower one leaning against it."""
    c = Works(stage, 38, 69, 74.75)
    if stage == 2:
        return c.floor(0, 12, 0, 17).floor(12, 30, 0, 22)
    lean = [(-1, 8.75), (20, 17.2), (31, 12)]
    tall = Shed(boards().r(5.5, 15, 11, 11.75, "alt").r(5.5, 15, 11.75, 12, "alt", T), [(7, 14, 11)])
    low = boards(start=.5).r(.5, 12, 4.5, 5, "alt", T).r(.5, 12, 4.25, 4.5, "alt", "other")
    side = boards(start=2.5)
    if stage:
        c.shell(12, 30, 0, 22, 12, tall, boards(), inner=(boards(), boards()), floor=True)
        c.shell(0, 12, 0, 17, 8, low, side, inner=(boards(), Wall(None)), floor=True)
        return trusses(c, (21.5, 11, .5), [(12, 12), (20, 16.5), (30, 12)])

    def front(face, off):
        def f(u, z, tone):
            return np.where(z / 4 < np.interp((u + .5) / 4 + off, *zip(*lean)) - .2, face(u, z, tone), -1)
        return f
    c.b(12, 30, 0, 22, 0, 18, front(tall, 12), None, None)
    c.b(12, 12.25, 0, 22, 0, 14, None, side, None)
    c.b(0, 12, 0, 17, 0, 14, front(low, 0), None, None)
    c.b(0, .25, 0, 17, 0, 8.75, None, side, None)
    slopes(c, [v if v[0] != -1 else (12, 14) for v in lean], -1, 22.75)
    slopes(c, [(-1, 8.75), (12, 14)], -1, 17.75)
    c.b(-1.25, -1, -1, 17.75, 7.75, 8.75, "metal", "same", Wall("metal", T))
    c.pipe([(-.25, 2.25, 7.75), (-.25, 2.25, .25)], .5)
    for q in (6, 12):
        c.pipe([(3, q, 10.5), (3, q, 13)], .5).ball(3, q, 13.25, .8, "metal", .7)
    return c


def stack(c, x, y, dp, dq, h):
    """Sawn planks in layers, with laths between them."""
    left, right = Wall("main"), Wall("main")
    for z in np.arange(0, h, 2):
        left.r(0, 99, z, z + .5, "main", R).r(0, 99, z + 1.75, z + 2, "main", T)
        right.r(0, 99, z, z + .5, "main", L)
        for u in np.arange(0, dq, 2):
            right.r(u, u + 1, z + .5, z + 1.75, "main", T)
        for u in np.arange(1, dp, 3):
            left.r(u, u + .75, z, z + .5, "main", L)

    def top(p, q, tone):
        out = np.full(p.shape, MATS["main"][T])
        out[q % 8 < 1] = MATS["main"][R]
        out[(q // 8 % 2 == 0) & ((p + 7 * (q // 8)) % 30 < 1)] = MATS["main"][R]
        return out
    c.layer().put(x, y, dp, dq, h, left, right, top)


def saw_shed_b(stage):
    c = Works(stage, 42, 63, 74.75)
    if stage == 2:
        return c.floor(0, 24, 0, 17)
    left = boards()
    right = Shed(boards(start=1.5).r(2.5, 13.5, 11, 12, "alt").r(2.5, 13.5, 12, 12.5, "alt", T), [(4, 12, 11)])
    c.shell(0, 24, 0, 16.5, 12, left, right, gr=None if stage else 5.5, floor=bool(stage), inner=(left, boards()))
    if stage:
        return trusses(c, (23, 12, 1), [(0, 12), (8.25, 17.5), (16.5, 12)], "p")
    slopes(c, [(-1, 11.5), (8.25, 17.75), (17.25, 11.75)], -1, 24.75, "p")
    c.b(-1, 24.75, -1.25, -1, 10.75, 11.5, "metal", "same", Wall("metal", T))
    c.pipe([(21.75, -.25, 10.75), (21.75, -.25, .25)], .5)
    stack(c, 8.5, 64.5, 8.5, 16, 7.5)
    stack(c, 23, 69.5, 8, 15.5, 8)
    c.layer()  # offcuts and sawdust
    melt(c, "industries/temperate/64/sawmill", (66, 1), (45, 48, 14, 15), 1.1)
    return c


def saw_shed_c(stage):
    """The large one, with a row of windows between two roofs."""
    c = Works(stage, 33, 69, 74.75)
    if stage == 2:
        return c.floor(-1, 28, -.5, 26)
    left = boards()
    right = Shed(boards(start=1).r(1.5, 14, 7, 8, "alt").r(1.5, 14, 8, 8.5, "alt", T).r(15, 26, 3.5, 4, "alt", T).r(15, 26, 3.25, 3.5, "alt", "other"), [(2, 13, 7)])
    if stage:
        c.shell(0, 28, 0, 26, 9.75, left, right, inner=(left, left), mat="alt")
        return c
    edge = [(-1, 10), (6, 13.5), (6.01, 17), (12, 20.25), (27, 11)]
    us, zs = zip(*edge)

    def gable(u, z, tone):
        return np.where(z / 4 < np.interp((u + .5) / 4, us, zs) - .2, right(u, z, tone), -1)
    c.b(0, 28, 0, 26, 0, 10.5, left, None, None)
    c.b(0, 28, 0, 26, 0, 21, None, gable, None)
    lights = Wall("alt").e(1, 27, 3.25, 2.5, 14, 16.5, "glass")
    c.b(0, 28, 6, 6.25, 13, 17.5, lights, None, None)
    slopes(c, [(-1, 10), (6, 13.5)], -1, 28.75, "p")
    slopes(c, [(5, 16.75), (12, 20.25), (27, 11)], -1, 28.75, "p")
    c.b(-1, 28.75, -1.25, -1, 9, 10, "metal", "same", Wall("metal", T))
    c.pipe([(25.5, -.25, 9), (25.5, -.25, .25)], .5)
    for p in (7, 14, 21):
        c.pipe([(p, 13, 19), (p, 13, 22)], .7).ball(p, 13, 22.25, 1.1, "metal", .7)
    return c


def logs(stage):
    if stage:
        return None
    c = Works(stage, 25, 71, 74.75)
    ends = [(25, 33), (33, 32), (27, 29), (40, 27), (35, 28), (32, 26), (43, 24), (37, 23), (31, 22), (47, 23), (41, 21), (36, 18),
            (51, 21), (46, 19), (43, 15), (37, 14), (57, 18), (53, 18), (50, 14), (44, 11)]
    return c.pile([(x, y + 34.5) for x, y in ends], 15, 1.75, (25, 67.5))


def trunks(stage):
    if stage:
        return None
    c = Works(stage, 19, 71, 74.75)
    ends = [(18.5, 34), (23.5, 31), (28, 28.5), (21.5, 26.5), (19, 23), (31.5, 26), (25.5, 23.5), (37, 23.5), (23.5, 20.5), (30, 22),
            (41, 22), (33, 19.5), (36.5, 19), (27.5, 17), (45, 19.5), (41, 16.5), (32.5, 15), (36.5, 13), (33.5, 10)]
    c.pile([(x, y + 32.5) for x, y in ends], 15, 1.75, (18.5, 66.5), "main", "alt")
    for x, y in ((31, 63.5), (29, 71)):
        p, q = c.on(x, y, 1.75)
        c.layer().log(p, q, 1.75, 14, 1.75, "main", "alt", "q")
    return c


SAWMILL = [saw_shed_a, saw_shed_b, saw_shed_c, logs, trunks]


# --- oil refinery ---
def posts_round(c, p, q, r, z, h, n, mat="metal", low=0., front=True, back=True, w=.35):
    """Railing posts round a tank."""
    x, y = c.spot(p, q)
    for k in range(n):
        a = 2 * np.pi * (k + .5) / n
        dx, dy = np.sin(a) * r, np.cos(a) * r / 2
        if dy >= 0 and front or dy < 0 and back:
            u, v = c.on(x / 4 + dx, y / 4 + dy)
            c.pipe([(u, v, z - low), (u, v, z + h)], w, mat, bias=1)
    return c


def hoop(c, p, q, r, z, mat="metal", n=48, w=.2, part=(0, 1)):
    """A rail all round."""
    x, y = c.spot(p, q)
    a = 2 * np.pi * np.linspace(*part, n)
    c.pipe([(*c.on(x / 4 + np.sin(b) * r, y / 4 + np.cos(b) * r / 2), z) for b in a], w, mat, bias=1)
    return c


def hazard(c, x, y, w, h, along, around="alt"):
    """The warning diamond of upstream's overlay, in a recess. x, y: its upper left corner on the picture."""
    m = MATS[around]
    u, v = (c.px + .5) / 4 - x, (c.py + .5) / 4 - y
    box = (u > -1) & (u < w + 1) & (v > -1) & (v < h + 1)
    c.over[box] = 0
    c.code[box] = m[L]
    c.code[box & (u < w) & (v > 0)] = m[T]
    inside = (u >= 0) & (u < w) & (v >= 0) & (v < h)
    a, b = (u / w - .5) * along, v / h - .5
    c.dye(inside, (32, 32, 32)).dye(inside & (a * b > 0) & (np.abs(a) > .04) & (np.abs(b) > .04), (236, 184, 16))
    rim = (np.abs(u / w - .5) > .5 - .25 / w) | (np.abs(b) > .5 - .25 / h)
    return c.dye(inside & rim, (72, 60, 20))


def striped_pipe(c, points, r=1., bands=("metal", "wood"), step=3.):
    """An upright pipe painted in two colours."""
    (p, q, z0), (_, _, z1) = points
    lo, hi = min(z0, z1), max(z0, z1)
    c.pipe([(p, q, lo), (p, q, hi)], r, bands[1])
    x, _ = c.spot(p, q)
    code = {MATS[bands[1]][t]: MATS[bands[0]][t] for t in (L, R, T)}
    z = c.z - r * 4
    band = (np.abs(c.px + .5 - x) < r * 4) & (np.floor((z / 4 - lo) / step) % 2 == 0) & (z >= lo * 4) & (z < hi * 4 - 1)
    foot = c.spot(p, q)[1]
    band &= np.abs(foot - z - c.py) < 3
    for a, b in code.items():
        c.code[band & (c.code == a)] = b
    return c


def gas_holder(stage):
    """A telescopic tank: the bell slides up inside its frame."""
    c = Works(stage, 32, 122, 128.75)
    p, q = c.on(31.5, 111.5)
    if stage == 2:
        c.hole(p, q, 21, 0)
        return posts_round(c, p, q, 21, 0, 2, 40, w=.4)

    def frame(u, z, tone):
        v = u / 4
        a = v / 21.2  # the angle
        out = np.full(u.shape, MATS["main"][R])
        out[z >= 57] = MATS["main"][T]
        t = np.abs((a / .48 + .5) % 1 - .5) * .48 * 21.2
        s = (a / .48 + .5) % 1
        out[np.abs(s * 13 - z / 4 - .5) < .45] = MATS["main"][L]
        out[t < .6] = MATS["main"][L]
        out[(t < .6) & ((a / .48 + .5) % 1 > .5) & (t > .3)] = MATS["main"][T]
        out[z < 3] = MATS["main"][L]
        return out
    c.round(p, q, 21.2, 0, 15, frame, None, ramp=(-2, None))
    c.hole(p, q, 21.2, 15, "main", T).hole(p, q, 20.4, 15, "main", L)
    bell = Wall("alt").r(-99, 99, 19, 19.25, "alt", L).r(-99, 99, 26.5, 27, "alt", T)
    top = 26 if stage else 27
    c.round(p, q, 20.3, 13, top, bell, None, ramp=(-2, None))
    if stage:
        c.ring(p, q, 20.3, top, "alt", T, .75).hole(p, q, 19.6, top, "alt", R)
        return c
    c.hole(p, q, 20.3, top, "alt", T)
    c.ring(p, q, 20.3, top, "alt", R, .3).ring(p, q, 13, top, "alt", R, .25).ring(p, q, 2, top + .25, "metal", R, .6)
    for k in range(12):
        a = 2 * np.pi * k / 12
        x, y = c.spot(p, q)
        c.pipe([(*c.on(x / 4 + np.sin(a) * n, y / 4 + np.cos(a) * n / 2), top) for n in (2.5, 20)], .13, "alt", split=-2)
    posts_round(c, p, q, 20.4, top, 2.5, 36).ring(p, q, 20.4, top + 2.4, "metal", T, .25)
    posts_round(c, p, q, 21.4, 15, 3.5, 40, low=.5, back=False).ring(p, q, 21.4, 18.4, "metal", T, .25, back=False)
    c.ring(p, q, 21.4, 16.6, "metal", R, .25, back=False)
    return hazard(c, 28.5, 96.5, 4.25, 4.25, -1)


def column(stage):
    """A striped tower with a ladder and a long pipe from its top."""
    c = Works(stage, 32, 122, 128.75)
    p, q = c.on(32, 109.5)
    if stage == 2:
        return c.hole(p, q, 11.4, 0)
    f = Wall("alt")
    for z in np.arange(5, 52, 9.2):
        f.r(-99, 99, z, z + 4.6, "main").r(-99, 99, z - .25, z, "alt", T).r(-99, 99, z + 4.35, z + 4.6, "main", T)
    f.r(-99, 99, 55, 56, "alt", T)
    c.round(p, q, 11.4, 0, 56, f, None, ramp=(-2, None))
    if stage:
        c.ring(p, q, 11.4, 56, "alt", T, .9).hole(p, q, 10.5, 56, "alt", R)
        return c
    c.hole(p, q, 11.4, 56, "roof", T).ring(p, q, 11.4, 56, "alt", T, .5).ring(p, q, 7, 56, "roof", R, .25)
    c.round(p, q, 1.6, 56, 57, "roof")
    c.pipe([(p, q, 57), c.see(32, 39, 60), c.see(33.5, 38.8, 60), c.see(37, 41, 60), c.see(41, 44.5, 60), c.see(43.8, 48.5, 60), (*c.on(45, 113.5), 61), (*c.on(45, 113.5), .5)], .95)
    for z in (8, 24, 40):
        c.pipe([(*c.on(42.5, 111.5), z), (*c.on(45, 113.5), z)], .4, "metal")
    # The ladder in its cage is painted, like upstream's.
    x, y = (c.px + .5) / 4, (c.py + .5) / 4
    top, foot = 109.5 - 56 + np.sqrt(np.clip(1 - ((x - 32) / 11.4) ** 2, 0, 1)) * 5.7, 109.5 + np.sqrt(np.clip(1 - ((x - 32) / 11.4) ** 2, 0, 1)) * 5.7
    on = (x >= 25) & (x < 27.5) & (y > top - 1) & (y < foot)
    c.dye(on & ((x < 25.5) | (x >= 27)), (64, 64, 64)).dye(on & (x >= 25.5) & (x < 25.75), (116, 116, 116)).dye(on & ((y * 4 % 4).astype(int) == 0), (64, 64, 64)).dye(on & ((y * 4 % 16).astype(int) == 2), (116, 116, 116))
    a, b = c.on(19, 114.5), c.on(23.5, 112)
    striped_pipe(c, [(*a, 0), (*a, 28)], .95)
    c.pipe([(*a, 28), (*a, 28.5), (*b, 28.5)], .85, "wood").pipe([(*a, 16.5), (*b, 16.5)], .85, "wood")
    hazard(c, 31, 65, 4, 4, 1, "main")
    return hazard(c, 31, 79, 4, 4, 1)


def distillery(stage):
    """A slim column with three platforms."""
    c = Works(stage, 32, 122, 128.75)
    p, q = c.on(31, 111)
    if stage == 2:
        return c.hole(p, q, 5.9, 0)
    f = Wall("alt")
    for z in (5, 17, 29, 41, 53, 63):
        f.r(-99, 99, z, z + .25, "alt", L)
    c.round(p, q, 5.9, 0, 65, f, None, ramp=(-2, None))
    c.round(p, q, 6.2, 0, 1, "alt", None, ramp=(-2, None))
    if stage:
        c.ring(p, q, 5.9, 65, "alt", T, .8).hole(p, q, 5.1, 65, "alt", R)
    else:
        c.hole(p, q, 5.9, 65, "alt", T).ring(p, q, 5.9, 65, "alt", R, .25)
    for z in (49, 36, 14.5):  # platforms: a wedge in front and to the right
        x, y = c.spot(p, q)
        a, b = p - 7, q - 6
        c.b(p - 6.2, p + 4, q + 1, q + 11, z, z + 1, "alt", "same", Wall("alt", T))
        c.b(p - 6.2, p + 1, q - 4.5, q + 2, z, z + 1, "alt", "same", Wall("alt", T))
        # The column stands in front of what lies behind it.
        c.round(p, q, 5.9, z - 4, z + 14, f, None, ramp=(-2, None)) if False else None
        for u, v, s, t in ((p + 1, q - 4.5, p - 6.2, q - 4.5), (p - 6.2, q - 4.5, p - 6.2, q + 11)):
            c.rail(max(u, s), min(v, t), min(u, s), max(v, t), z + 1, 2.25, 1.75, "wood")
    if stage:
        return c
    a, b = c.on(26.5, 110.5), c.on(31, 111)
    c.pipe([(*a, 64.5), (*a, 72.5)], .95).pipe([(*b, 65), (*b, 77)], .95, "wood")
    c.round(*b, 1.3, 77, 82, "steel")
    c.layer()
    melt(c, "industries/temperate/64/oil_refinery", (131, 1), (26, 4, 14, 25), 1.6, outline=2.4, skip=((148, 148, 148), (116, 116, 116), (64, 64, 64), (16, 16, 16), (168, 168, 168)))
    v = c.on(22.7, 115)
    c.pipe([(*v, .5), (*v, 62.5)], .95, "wood")
    for z in (62, 48, 36.5, 23):
        c.pipe([(*v, z), (*c.on(26.5, 113.5), z)], .85, "wood")
    return c


def cracker(stage):
    """A frame of concrete beams with vessels hung in it."""
    c = Works(stage, 33, 118, 128.75)
    P, Q, w, h = 26, 18, 2.4, 50.5
    lower, upper = 12, 35

    def leg(p, q):
        c.b(p, p + w, q, q + w, 0, h, "alt", "same", Wall("alt", T))

    def beam(p0, p1, q0, q1, z, h=2):
        c.b(p0, p1, q0, q1, z, z + h, "alt", "same", Wall("alt", T))
    for p, q in ((P, Q), (0, Q), (P, 0), (0, 0), (10.5, 0), (10, Q)):
        if p in (10.5, 10):
            c.b(p, p + w, q, q + w, upper + (2 if q else 0), h, "alt", "same", Wall("alt", T))
        else:
            leg(p, q)
    for z in (lower, upper):
        beam(P + .3, P + 2, w, Q, z)
        beam(w, P, .3, 2, z)
        beam(.3, 2, w, Q, z - 1)
    beam(w, P, Q + .3, Q + 2, lower)
    beam(w, P, Q + .3, Q + 2, upper + 2)
    beam(w, 10.5, .3, 2, h - 2)
    beam(w, 10, Q + .3, Q + 2, h - 2)
    if stage:
        beam(12, 14, w, Q, upper)
    for a, b in (((P + 1, Q / 2 + 1, upper), (P + 1, 2, lower + 2)), ((P + 1, Q / 2 + 1, upper), (P + 1, Q, lower + 2)), ((P * .55, 1, upper), (3, 1, lower + 2)), ((P * .55, 1, upper), (P, 1, lower + 2)),
                 ((1, Q * .6, upper - 1), (1, Q, lower + 1)), ((P * .5, Q + 1, upper + 2), (3, Q + 1, lower + 2)), ((P * .5, Q + 1, upper + 2), (P, Q + 1, lower + 2))):
        c.pipe([a, b], .55, "alt")
    if stage == 2:
        return c

    def vessel(p0, p1, q0, q1, z0, z1, mat, step=99):
        f = Wall(mat).r(0, 99, z1 - .5, z1, mat, T).e(2, 20, 2.5, .25, z0, z1, mat, "other")
        c.b(p0, p1, q0, q1, z0, z1, f, f, Wall(mat, T))
    vessel(17, 24, 1, 9, 27, 36, "main")
    vessel(12, 18, 5, 9.5, 22, 34, "wood")
    c.turned(15, 7.25, [(18.5, .8), (20, 2), (22, 3.4)], "wood", None, ramp=(-.35, .35))
    vessel(3.5, 10, 7.5, 13.5, 21, 29, "main")
    vessel(3, 7, 13, 21, 22, 32, "main")
    c.turned(6.8, 11, [(29, 3.6), (37.5, 3.6), (39, 2.8), (39.75, 1.2)], "wood", "wood", ramp=(-.35, .35))
    c.round(6.8, 11, 3.8, 30, 30.75, "wood", None).round(6.8, 11, 3.8, 36, 36.75, "wood", None)
    if stage == 1:
        return c
    for x, y, z, n in ((6.8, 107.5, 28.5, 8), (10.8, 109.5, 28.5, 9)):
        v = c.on(x, y)
        striped_pipe(c, [(*v, 0), (*v, z)], .95)
        c.pipe([(*v, z), (*v, z + .5), (v[0], v[1] + n, z + .5)], .85, "wood")
        c.pipe([(*v, 14.5), (v[0], v[1] + n + 6, 14.5)], .85, "wood")
    c.layer()
    for path in (((16.5, 71), (16.5, 65), (20.5, 67)), ((24.5, 65), (24.5, 61), (44.5, 71), (44.5, 78)), ((26, 74), (26, 67.5), (30.5, 67.5), (36.5, 70.5), (36.5, 82)), ((30, 73), (30, 70), (38, 74))):
        c.pipe([c.see(x, y, 40) for x, y in path], .9, "wood")
    for x, y, n, r in ((38.5, 117.5, 5, 7), (56.5, 118.5, 16, 8), (52.5, 120.5, 15, 8), (48.5, 122.5, 13, 8), (42.5, 114.5, 6, 7)):
        a = c.on(x, y)
        c.pipe([(*a, 0), (*a, r), (a[0] + n, a[1], r)], .9, "wood")
    a = c.on(28.5, 112.5)
    c.pipe([(*a, 0), (*a, 8.5), (a[0], a[1] + 4, 8.5)], .9, "wood")
    # The front leg stands before the pipes of the frame.
    f = Wall("alt")
    c.b(0, w, 0, w, 0, h, f, f, Wall("alt", T))
    return c


def coker(stage):
    """A square bin on legs with four pumps in front."""
    c = Works(stage, 34, 115, 128.75)
    S, w = 12.5, 2.4
    e = S - w
    for p, q in ((e, e), (0, e), (e, 0), (0, 0)):
        c.b(p, p + w, q, q + w, 0, 38 if stage < 2 else 40 if p == q == 0 else 38, "alt", "same", Wall("alt", T))
    for z in (8, 18, 28) if stage < 2 else (8, 18, 28, 35):
        for v in ((w, e, .4, 2), (w, e, e + .4, S), (.4, 2, w, e), (e + .4, S, w, e)):
            c.b(*v, z, z + 1.75, "alt", "same", Wall("alt", T))
    if stage == 2:
        return c
    lo, hi = 38.5, 53
    f = Wall("main").r(0, 99, hi - .75, hi, "main", T).r(0, 99, lo + 7, lo + 7.25, "main", "other")
    c.b(-1.25, S + 1.25, -1.25, S + 1.25, lo - 2, lo, Wall("main").r(0, 99, lo - .5, lo, "main", T), "same", Wall("main", T))
    c.wall(*c.at(52, 48), *c.at(0, 48), px(lo), px(hi), "main", L, "back")
    c.wall(*c.at(48, 0), *c.at(48, 52), px(lo), px(hi), "main", R)
    c.b(0, 13, 0, 13, lo, hi, f, f, None)
    c.rim_(0, 13, 0, 13, hi - .5, hi, .75, "main")
    if stage:
        return c
    for x, y, z in ((17, 105, 32), (25, 103, 30)):
        v = c.on(x, y)
        striped_pipe(c, [(*v, 0), (*v, z)], .95)
        for zz in (z, z - 12):
            c.pipe([(*v, zz), (*v, zz + .5), (v[0], v[1] + 5, zz + .5)], .85, "wood")
    c.layer()
    a, b = c.on(39, 118.5), c.on(47, 114.5)
    for v in (b, a):
        striped_pipe(c, [(*v, 0), (*v, 34)], .95)
    for z in (21.5, 34):
        c.pipe([(*a, z), (*b, z)], .9, "wood")
    tops = []
    for x, y in ((16, 113.5), (22, 116.5), (28, 119.5), (34, 122.5)):
        v = c.on(x, y)
        c.round(*v, 3, 0, 5, "metal", None, ramp=(-.3, .5)).round(*v, 3.2, 0, .75, "metal", None, ramp=(-.3, .5))
        c.turned(*v, [(5, 3), (7.5, 3), (8.5, 2), (9.5, 1.4)], "wood", "wood", ramp=(-.3, .4))
        for k in np.arange(-2.5, 3, 1.25):  # bolts on the flange
            c.pipe([c.see(x + k, y - 5 + 1.5 * np.sqrt(1 - (k / 3) ** 2), 6), c.see(x + k, y - 6 + 1.5 * np.sqrt(1 - (k / 3) ** 2), 6)], .25, "wood", split=-2, bias=2)
        c.pipe([(*v, 9), (*v, 19)], .95)
        tops.append((*v, 19))
    c.pipe([tops[0], tops[-1]], .95)
    return c


OIL_REFINERY = [gas_holder, column, distillery, cracker, coker]


# --- oil rig ---
def guard(c, spots, z, h=2.5, step=4, mat="wood"):
    """A railing along a line of places (p, q)."""
    for (p0, q0), (p1, q1) in zip(spots, spots[1:]):
        c.rail(max(p0, p1), min(q0, q1), min(p0, p1), max(q0, q1), z, h, step, mat)
    return c


def rig(stage):
    c = Works(stage, 56, 135, 172.75, 160)
    # Legs in the sea: middle of the foot on the picture.
    legs = [(58.5, 106), (25, 123.5), (106, 130), (74, 146.5)]
    for k in ((0, 1), (2, 3)):
        (xa, ya), (xb, yb) = legs[k[0]], legs[k[1]]
        # The pipe ends inside the leg in front, not on it.
        a, b = c.see(xa, ya - 7.75, -15), c.see(xb + 8.5, yb - 6.5 - 4.25, -15)
        c.pipe([a, b], 2.6, "metal", split=.85)
        c.code[c.code == MATS["metal"][R]] = MATS["metal"][L]  # the overlay of the 1x brings the light
        c.pipe([(a[0], a[1], a[2] + 1.6), (b[0], b[1], b[2] + 1.6)], .3, "metal", split=-2)
    for x, y in legs:
        p, q = c.on(x, y, -26)
        f = Wall("metal").r(-99, 99, -14, -13.75, "metal", R).r(-99, 99, -7, -6.75, "metal", R)
        c.round(p, q, 8, -26, 0, f, None, ramp=(2, None)).hole(p, q, 8, 0, "metal", R)
        c.round(p, q, 8.75, -13, -10, "metal", None, ramp=(2, None)).ring(p, q, 8.75, -10, "metal", R, .75, back=False)
        # Rungs and the mark of the water line.
        x0 = x + 3
        run = (np.abs((c.px + .5) / 4 - x0) < .75) & (c.code == MATS["metal"][L]) & ((c.py // 3) % 2 == 0) & (c.py > (y - 9) * 4)
        c.code[run] = MATS["metal"][R]
    if stage == 2:
        return foam(c, stage)
    if not stage:  # the flare boom, behind the platform
        def at(x, y):
            return c.see(x, y, -30)
        top, mid, low, tip = at(106, 88), at(117, 92.5), at(120, 100.5), at(153.5, 83)
        for a in (top, mid, low):
            c.pipe([a, tip], .6, bias=0)
        for k in (.12, .3, .48, .66, .84):
            q = [tuple(a[i] + (tip[i] - a[i]) * k for i in range(3)) for a in (top, mid, low)]
            c.pipe([q[0], q[1], q[2], q[0]], .4, bias=0)
            k += .16
            r = [tuple(a[i] + (tip[i] - a[i]) * k for i in range(3)) for a in (top, mid, low)]
            c.pipe([q[0], r[1]], .35, bias=0).pipe([q[1], r[2]], .35, bias=0)
        p, q, z = c.see(153, 83.5, -30)
        c.round(p, q, 2, z, z + 5, "roof", None, ramp=(-.3, .5)).hole(p, q, 2, z + 5, "base", L).ring(p, q, 2, z + 5, "roof", R, .4)
        c.ring(p, q, 2.4, z + 1.5, "metal", T, .5, back=False)
    deck = Wall("main").r(0, 99, 7, 10.5, "wood").r(0, 99, 10.25, 10.5, "wood", T).r(0, 99, 6.75, 7, "main", L).e(6, 70, 8, .25, 0, 7, "main", "other").r(0, 99, 3.5, 3.75, "main", "other")
    bay = (-14, 0, 32, 52)
    c.b(0, 50, 0, 32, 0, 10.5, deck, deck, None).b(0, 1, 52, 64, 0, 10.5, None, deck, None)
    pit = (-12, 2.5, 34, 47)
    c.wall(*c.at(pit[1] * 4, pit[2] * 4), *c.at(pit[1] * 4, pit[3] * 4), 13, 42, Wall("main").r(0, 99, 9.75, 10.5, "main", T).r(0, 99, 6.5, 6.75, "main", L), R)
    c.wall(*c.at(pit[1] * 4, pit[3] * 4), *c.at(pit[0] * 4, pit[3] * 4), 13, 42, Wall("main").r(0, 99, 9.75, 10.5, "main", T).r(0, 99, 6.5, 6.75, "main", R), L, "back")
    c.b(*bay, 0, 10.5, deck, deck, None)
    plates = MATS["roof"][T]

    def cover(p, q):
        out = np.full(p.shape, plates)
        out[(p > pit[0]) & (p < pit[1]) & (q > pit[2]) & (q < pit[3])] = -1
        edge = (p > pit[0] - .75) & (p < pit[1] + .75) & (q > pit[2] - .75) & (q < pit[3] + .75) & (out >= 0)
        out[edge] = MATS["main"][T]
        out[(p >= 0) & ((q % 16 < .25) | (p % 16 < .25)) & ~edge & (out >= 0)] = MATS["roof"][R]
        out[(p < 0) & ((q < bay[2]) | (q > bay[3]))] = -1
        return out
    c.surface(-14, 50, 0, 64, lambda p, q: np.full(p.shape, 10.5), cover)
    guard(c, [(50, .25), (.25, .25), (.25, 32)], 10.5)
    guard(c, [(.25, 52), (.25, 63.75)], 10.5)
    guard(c, [(0, 32.25), (-13.75, 32.25), (-13.75, 51.75)], 10.5)
    guard(c, [(pit[1] + .5, pit[2] - .5), (pit[0] - .5, pit[2] - .5)], 10.5, 1.5, 4, "metal")
    # The hall in the middle with the drilling floor on top.
    hall = Wall("main").e(1, 60, 2, 1, 11, 23, "main", "other").r(0, 99, 22.5, 23, "main", L)
    c.b(7.5, 28, 1.5, 48, 10.5, 23, hall, hall, Wall("roof"))
    # In the 1x its long wall runs on under the offices.
    x0, y0 = c.at(30, 6)
    sheets = (c.px < x0) & (c.z >= 42) & (c.py >= y0 - 92 + (x0 - c.px) / 2) & np.isin(c.code, MATS["main"])
    c.code[sheets] = np.where(((c.px - x0) // 4 - 1) % 2 == 0, MATS["main"][L], MATS["main"][R])[sheets]
    floor = Wall("wood").r(0, 99, 26.25, 26.5, "wood", T)
    c.b(7, 30, 9, 37.5, 23, 26.5, floor, floor, Wall("roof"))
    c.b(12.5, 17, 20, 24.5, 26.5, 26.5, None, None, Wall("metal", L))
    c.rim_(12, 17.5, 19.5, 25, 26.5, 27, .5, "metal")
    guard(c, [(7.25, 9), (7.25, 37.25), (30, 37.25)], 26.5)
    # Living quarters.
    left, right = Wall("main"), Wall("main")
    for f, us, wide in ((left, (1.5, 7.5, 13.5, 19.5), 4.25), (right, (1.25, 6.75), 4)):
        f.r(0, 99, 10.5, 13, "wood").r(0, 99, 12.75, 13, "wood", T).r(0, 99, 33, 36, "wood").r(0, 99, 35.75, 36, "wood", T)
        for k in range(4):
            z = 14 + 4.75 * k
            f.r(0, 99, z - .75, z - .5, "main", "other")
            for u in us:
                f.r(u - .25, u + wide + .25, z, z + .5, "main", T).glass(u, u + wide, z + .5, z + 3.5, 2, 1, "main", border=False).r(u, u + wide, z + 3.25, z + 3.5, "main", "other")
    c.b(9, 34, 45, 57, 10.5, 36, left, right, None)
    c.floor(9, 34, 45, 57, 35.5, "roof")
    c.rim_(9, 34, 45, 57, 35.25, 36, .6, "wood")
    c.aircon(14, 48, 35.5, 3).b(26, 30, 48, 53, 35.5, 38, Wall("alt").r(1, 2, 35.5, 37.5, "wood"), "alt", "roof")
    c.mast(28, 50, 38, 46)
    # Offices under the helicopter deck. Their side wall is seen in full: hall and drilling floor end at it.
    c.layer()
    front, side = Wall("glass"), Wall("main")
    for z in (11.5, 18.5, 25.5):
        front.e(0, 40, 4, 1, z, z + 6.5, "wood").e(1, 40, 4, .75, z, z + 6.5, "wood", "other").r(0, 99, z + 2, z + 2.25, "wood")
        for u in (4, 9.5):
            side.r(u, u + 4.5, z + 1, z + 6, "wood", L).glass(u + .75, u + 4, z + 1, z + 5.75, 2, 1, "wood", border=False).r(u - .25, u + 4.75, z + .5, z + 1, "main", T)
        front.r(0, 1.5, z, z + 7, "wood")
        side.r(0, 1.5, z, z + 7, "wood")
    side.r(15.5, 20, 8, 33, "wood").r(16.5, 19, 18, 32, "base")
    c.b(22, 55, 2, 21, 8.75, 32, front, side, None)
    for z in (17, 24):
        c.b(21, 56, 1, 20, z, z + 1.5, Wall("main").r(0, 99, z + 1.25, z + 1.5, "main", T), "same", Wall("main", T))
        guard(c, [(56, 1), (21, 1), (21, 20)], z + 1.5, 1.75, 4)
    c.b(21, 56, 1, 20, 10.5, 12, Wall("main").r(0, 99, 11.75, 12, "main", T), "same", Wall("main", T))
    # Its lowest balcony: slats.
    slats = Wall("main", T).e(0, 60, 2, 1, 12, 14.5, "wood").r(0, 99, 14.25, 14.5, "main", T)
    c.b(21, 56, 1, 1.25, 12, 14.5, slats, None, None).b(21, 21.25, 1, 20, 12, 14.5, None, slats, None)
    # The helicopter deck: a square with one round corner.
    z0, z1 = 32.5, 35.5
    square = [(51.5, 22), (22.5, 22), (22.5, 2), (27, -3.25), (32, -7), (37, -9.6), (41.5, -10.5), (45, -10), (48, -8), (50.5, -5), (52, -1), (52.5, 3)]
    ring = [c.at(p * 4, q * 4) for p, q in square]
    c.prism(ring, int(z0 * 4), int(z1 * 4), Wall("wood").r(0, 999, z1 - .25, z1, "wood", T).r(0, 999, z0 + 1.25, z0 + 1.5, "wood", T), Wall("roof", T))
    edge = square[2:] + [square[0]]
    for (p0, q0), (p1, q1) in zip(edge, edge[1:]):
        c.wire([(p0, q0, z1 + 1.5), (p1, q1, z1 + 1.5)], "wood", R)
    for p, q in [(22.5, q) for q in range(2, 23, 4)] + [(p, 22) for p in range(24, 52, 4)] + [(52, q) for q in (4, 8, 12, 16, 20)] + square[3:-1] + [((p0 + p1) / 2, (q0 + q1) / 2) for (p0, q0), (p1, q1) in zip(square[2:6], square[3:7])]:
        c.b(p - .2, p + .2, q - .2, q + .2, z1 - 1, z1 + 2, "wood")
    if stage:
        return foam(c, stage)
    helipad(c, z1)

    def mast(p, q, s, z0, z1, step=5, w=1):
        """Four posts with rungs and crosses."""
        for a, b in ((p + s - w, q + s - w), (p, q + s - w), (p + s - w, q), (p, q)):
            c.b(a, a + w, b, b + w, z0, z1, "metal")
        n = max(int(round((z1 - z0) / step)), 1)
        for k in range(n + 1):
            z = z0 + (z1 - z0 - .75) * k / n
            for v in ((p, p + s, q + s - .6, q + s), (p + s - .6, p + s, q, q + s), (p, p + s, q, q + .6), (p, p + .6, q, q + s)):
                c.b(*v, z, z + .75, "metal")
            if k < n:
                zz = z0 + (z1 - z0 - .75) * (k + 1) / n
                c.pipe([(p + .5, q, z), (p + s - .5, q, zz)], .25).pipe([(p, q + .5, zz), (p, q + s - .5, z)], .25)

    def house(p, q, dp, dq, z0, z1):
        f = Wall("metal").r(0, 99, z1 - .5, z1, "metal", T).r(0, 99, z0, z0 + .5, "metal", T).e(2, 30, 2, .25, z0 + .5, z1 - .5, "metal", "other")
        c.b(p, p + dp, q, q + dq, z0, z1, f, f, Wall("metal", T))
        c.rail(p + dp, q, p, q, z1, 1.5, 2).rail(p, q, p, q + dq, z1, 1.5, 2)
    mast(11.5, 18.5, 6.5, 26.5, 46.5)
    c.b(20, 21, 18, 19, 26.5, 46.5, "metal")
    house(10.5, 17, 12, 8, 46.5, 53)
    mast(12, 19, 6, 53, 72.5)
    house(11, 18, 8, 8, 72.5, 79)
    mast(13.5, 20.5, 3, 79, 92.5, 4.5, .9)
    house(13, 20, 4, 4, 92.5, 99.5)
    c.pipe([(15, 22, 60), (15, 22, 96)], .5)  # the drill string
    melt(c, "industries/temperate/64/oilrig", (1, 1), (146, 52, 14, 32), 1.6, outline=2.4, skip=((148, 148, 148), (116, 116, 116), (64, 64, 64), (16, 16, 16), (168, 168, 168)))
    return foam(c, stage)


def helipad(c, z):
    """The painted circle and its lamps. Their colours blink, so they are kept exactly."""
    c0 = 18.5, 78
    x, y = (c.px + .5) / 4, (c.py + .5) / 4
    top = c.code == MATS["roof"][T]
    d = np.hypot((x - c0[0]) / 12, (y - c0[1]) / 5.6)
    c.dye(top & (np.abs(d - 1) < .055), (255, 255, 255)).dye(top & (np.abs(d - .935) < .012), (216, 216, 216)).dye(top & (np.abs(d - 1.065) < .012), (216, 216, 216))
    # An H, lying flat.
    for u0, u1, v0, v1 in ((-3.2, -2.2, -4, 4), (2.2, 3.2, -4, 4), (-2.2, 2.2, -.5, .5)):
        p, q = ((y - c0[1]) * 2 - (x - c0[0])) / 2, ((y - c0[1]) * 2 + (x - c0[0])) / 2
        c.dye(top & (p >= u0) & (p < u1) & (q >= v0) & (q < v1), (216, 216, 216))
    from pathlib import Path

    from PIL import Image
    a = np.asarray(Image.open(Path(__file__).resolve().parents[2] / "graphics/industries/temperate/64/oilrig_overlaynormal.png").convert("RGBA"))
    for i, j in zip(*np.nonzero(a[70:90, 1:40, 3])):
        r, g, b = (int(v) for v in a[70 + i, 1 + j, :3])
        if b == 0:
            k, m = (69 + i) * 4 + 1, j * 4 + 1
            c.over[k:k + 2, m:m + 3] = c.over[k - 1:k + 3, m + 1:m + 2] = (r, g, b, 255)


def foam(c, stage):
    return melt(c, "industries/temperate/64/oilrig", (1, 1 + 173 * stage), (0, 88, 125, 80), 1.2, where=c.code == 0)


OILRIG = [rig]


# --- farm ---
def farmhouse(stage):
    """Two stone houses round a yard."""
    if stage:
        return None
    c = Works(stage, 64, 79, 80.75, 96)

    def stones(*windows, corners=()):
        f = Wall("alt").r(0, 99, 0, .5, "alt", "other")
        for u0, u1, z0, z1, n in windows:
            f.win(u0, u1, z0, z1, n, 2, "pale", True, wide=.25)
        for u, s in corners:  # corner stones
            for k, z in enumerate(np.arange(.5, 14, 1.25)):
                f.r(u, u + s * (1.25 if k % 2 else .75), z, z + 1, "alt", T) if s > 0 else f.r(u - (1.25 if k % 2 else .75), u, z, z + 1, "alt", T)
        return f

    def door(f, u, w=2.75, h=5.5):
        f.r(u - .5, u + w + .5, 0, h + .5, "alt", "other").r(u, u + w, .25, h, "wood").e(u + .5, u + w, .75, .25, .5, h - .25, "wood", L).r(u - .75, u + w + .75, h + .5, h + 1, "alt", T)
        return f
    slate = "roof"
    # Left house: a wing with its gable to the left, one with its gable to the right.
    left = stones((3, 7.25, 7.5, 12, 3), (1, 3.75, .75, 5, 1), corners=((0, 1),))
    right = stones((1, 3.75, 1, 5, 1), (6, 9, 1, 5, 2), corners=((0, 1),))
    c.shell(31.5, 48.5, 10.5, 17, 9.75, door(Wall("alt"), 2), stones((1, 4, .75, 5.5, 2), (2, 4.75, 8, 12.75, 2), corners=((0, 1),)), gr=5.25, floor=False)
    c.pitched(31, 49, 9.75, 17.75, 9.25, 6.25, "p", slate, skin="slates")
    c.shell(38.5, 48.5, 1.5, 12, 8.25, left, right, gl=6.5, floor=False)
    c.pitched(37.5, 49.5, .75, 14, 7.5, 7.5, "q", slate, skin="slates")
    # Its dormer.
    small = Wall("alt").win(1, 4, 8.5, 12, 2, 2, "pale", True, sill=.5)
    c.shell(38.75, 43, 5, 9.5, 11.25, Wall("alt"), small, gr=3, floor=False, z0=8)
    c.pitched(38.25, 44, 4.25, 10.25, 11, 3.5, "p", slate, skin="slates")
    c.chimney(42, 12, 13, 19, "alt", 2.5)
    # Right house.
    front = stones((2, 4.75, 1, 5, 2), (7, 9.75, 1, 5, 2), (1.75, 4.5, 7.5, 11.5, 2), (7.5, 10, 7.5, 11.5, 2), (12.5, 15.25, 7.5, 11.5, 2), corners=((0, 1),))
    side = stones((1, 3.5, 7.5, 11.5, 2), (6.5, 9, 1, 5, 2), corners=((0, 1), (10, -1)))
    c.shell(17, 33.25, 17, 27, 12.5, door(front, 12), side, gr=6, floor=False)
    c.pitched(16.25, 34, 16, 28, 12, 6.75, "p", slate, skin="slates")
    c.chimney(28.5, 20, 16, 21.5, "alt", 2.5)
    c.b(17, 17.5, 21, 23, 12.5, 14.5, None, None, None)
    # Garden walls with a coping.

    def coping(p0, p1, q0, q1, h=2.5):
        f = Wall("main").e(1, 60, 2, .25, 0, h, "main", "other").r(0, 99, h / 2, h / 2 + .25, "main", "other").r(0, 99, h - .5, h, "main", T)
        c.b(p0, p1, q0, q1, 0, h, f, f, Wall("main", T))
    coping(16, 38, .25, 1.25)
    coping(0, 13, 0, 1)
    coping(0, 1, 1, 19)
    coping(17, 18, 8, 17, 3)
    return c


def field_barn(c, p0, q0, wide=15.5, deep=18, trim=None, wall=(10, 18)):
    """An open shed on posts: gable to the left, a brick wall at the far end."""
    p1, q1 = p0 + wide, q0 + deep
    edge = trim or "metal"
    bricks = Wall("main").e(1.5, 30, 3, .25, 0, 11, "main", "other").e(.25, 30, 1, .25, 0, 0, "main")
    for z in np.arange(1.5, 11, 1.5):
        bricks.r(0, 99, z, z + .25, "main", "other")
    c.b(p0 + .5, p0 + 1, q0 + wall[0], q1 - .5, 0, 10, bricks, bricks, None)
    c.b(p0 + .5, p1 - .5, q1 - 1, q1 - .5, 0, 10, bricks, None, None)
    for p in (p1 - 1, p0):
        for q in (q1 - 1, q0 + deep / 2, q0):
            c.b(p, p + 1, q, q + 1, 0, 10, "metal")
            if q < q1 - 1:
                c.pipe([(p + .5, q + 1, 7), (p + .5, q + 3, 9.5)], .35)
    for q in (q0 + deep / 2, q0):
        c.b(p0, p1, q, q + .75, 9, 10, "metal")
    c.b(p0, p0 + .75, q0, q1, 9, 10, "metal")

    def gable(u, z, tone):
        v, w = (u + .5) / 4, z / 4 - 10
        high = 4.25 * (1 - np.abs(v / wide * 2 - 1))
        out = np.where(w < high, MATS["metal"][tone], -1)
        out[(w < high) & ((u + 2) % 8 < 1)] = MATS["metal"][R if tone == L else L]
        out[(w < high) & (w > high - .75)] = MATS[edge][T if trim is None else tone]
        return out
    c.b(p0, p1, q0, q0 + .25, 9.5, 16, gable, None, None)
    c.pitched(p0 - .75, p1 + .75, q0 - .5, q1 + .5, 9.75, 4.5, "q", "roof", trim=edge, eave=edge)
    if trim:
        for q in (q0, q1):
            c.b(p0 + wide / 2 - .25, p0 + wide / 2 + .25, q, q + .5, 14, 16.25, trim)


def cattle_barns(stage, trim=None):
    if stage:
        return None
    c = Works(stage, 42, 76, 80.75)
    field_barn(c, 15.25, -7.25, trim=trim, wall=(8, 18))
    c.layer()
    field_barn(c, 0, 0, trim=trim)
    return c


def hay_barn(stage):
    if stage:
        return None
    c = Works(stage, 32, 75, 80.75)
    gate = boards(start=1.5)
    gate.r(1.25, 17.75, 0, 9.75, "alt", "other").r(1, 18, 9.75, 10.25, "alt", T)
    n = 3.75
    for k in range(4):
        u = 2 + k * n
        gate.r(u, u + n, 0, 9.25, "wood").e(u + .75, u + n, .75, .25, 0, 9.25, "wood", L)
        for z in (0, 4.25, 8.5):
            gate.r(u, u + n, z, z + .75, "wood", T)
        gate.r(u, u + .5, 0, 9.25, "wood", T).r(u + n - .25, u + n, 0, 9.25, "wood", L)
    z, struts = (.75, 4.25, 5, 8.5), []

    def front(u, w, tone):
        out = gate(u, w, tone)
        a, b = (u + .5) / 4 - 2, (w + .5) / 4
        s = (a % n) / n
        for k, (lo, hi) in enumerate(((.75, 4.25), (5, 8.5))):
            t = np.where((a // n).astype(int) % 2 == k, s, 1 - s)
            on = (a > 0) & (a < 4 * n) & (b > lo) & (b < hi) & (np.abs((b - lo) / (hi - lo) - t) < .1)
            out[on] = MATS["wood"][T]
        return out
    roof = 4.25
    c.b(0, 19, 0, 19, 0, 12, boards(), None, None)

    def right(u, w, tone):
        v = (u + .5) / 4
        return np.where(w / 4 < 12 + roof * (1 - np.abs(v / 9.5 - 1)), front(u, w, tone), -1)
    c.b(0, 19, 0, 19, 0, 18, None, right, None)
    c.pitched(-.75, 19.75, -.75, 19.75, 11.75, 4.75, "p", "roof", trim="alt")
    for p in (4, 9.5, 15):  # ventilators
        c.b(p, p + 1.5, 9, 10, 15.75, 17.5, "alt", "same", "roof")
    return c


def silos(stage):
    if stage:
        return None
    c = Works(stage, 32, 78, 80.75)
    for x, y, top in ((33, 57, 37), (48, 64, 37)):
        p, q = c.on(x, y)
        f = Wall("alt")
        for z in np.arange(3, top, 3):
            f.r(-99, 99, z, z + .25, "alt", L)
        c.round(p, q, 6, 0, top, f, None, ramp=(-2, None)).hole(p, q, 6, top, "alt", T)
        c.ring(p, q, 6, top, "alt", R, .25).ring(p, q, 3, top, "alt", R, .25)
        # The filling pipe on the left, a caged ladder on the right, gear on the lid.
        a = c.on(x - 4, y + 2.6)
        c.pipe([(*a, .5), (*a, top + 1), (*c.on(x - .5, y), top + 3)], .85)
        for z in (9, 18, 27):
            c.round(p, q, 6.1, z, z + .4, "metal", None, ramp=(2, None))
        b = c.on(x + 3, y + 2.9)
        for d in (-.9, .9):
            v = c.on(x + 3.4 + d, y + 2.7 - .3 * d)
            c.pipe([(*v, 0), (*v, top + 1.5)], .28)
        for z in np.arange(1, top, 1):
            c.pipe([(*c.on(x + 2.5, y + 3), z), (*c.on(x + 4.3, y + 2.4), z)], .15, split=-2)
        for z in np.arange(6, top, 4):
            c.pipe([(*c.on(x + 2.3, y + 3), z), (*c.on(x + 3, y + 4), z), (*c.on(x + 4.2, y + 3.7), z), (*c.on(x + 4.6, y + 2.4), z)], .2)
        c.round(p, q, 1.6, top, top + 2.5, "metal")
        c.pipe([(p, q, top + 2), (*c.on(x + 3, y - 1), top + 2)], .5)
    return c


def pig(c, x, y, flip=False):
    """x, y: under the middle of the pig."""
    s = -1 if flip else 1
    u, v = ((c.px + .5) / 4 - x) * s, y - (c.py + .5) / 4
    skin, light, dark = (232, 148, 116), (252, 188, 160), (188, 108, 76)

    def oval(a, b, ra, rb):
        return np.hypot((u - a) / ra, (v - b) / rb) < 1
    for a in (-1.3, -.7, .8, 1.4):
        c.dye((np.abs(u - a) < .22) & (v >= 0) & (v < 1), dark)
    c.dye(oval(0, 1.35, 2, .85), skin).dye(oval(0, 1.65, 1.7, .45), light).dye(oval(1.9, 1.4, .75, .6), skin).dye(oval(1.8, 1.6, .5, .3), light)
    return c.dye(oval(2.6, 1.25, .22, .3), dark).dye(oval(1.6, 2.05, .3, .22), dark).dye((np.abs(u + 2.1) < .13) & (np.abs(v - 1.7) < .4), dark)


def pig_pen(stage):
    if stage:
        return None
    c = Works(stage, 32, 78, 80.75)
    f = Wall("main").r(0, 99, 3, 3.5, "main", T).r(0, 99, 1.5, 1.75, "main", "other").e(1.5, 40, 3, .25, 1.75, 3, "main", "other").e(0, 40, 3, .25, 0, 1.5, "main", "other")
    c.b(0, 28.5, 27.5, 28.5, 0, 3.5, f, None, Wall("main", T)).b(27.5, 28.5, 0, 28.5, 0, 3.5, None, f, Wall("main", T))
    # The trough.
    a, b = c.on(18, 61.5), c.on(33.5, 53.5)
    c.b(a[0] - .8, a[0] + 1.2, a[1], b[1], 0, 1.75, Wall("metal").r(0, 99, 1.5, 1.75, "metal", T), "same", Wall("metal", T))

    def feed(p, q, tone):
        return np.where((p >= 1) & (p < 7) & (q > 1) & (q < (b[1] - a[1]) * 4 - 2), np.where(q % 12 < 1, MATS["metal"][T], MATS["wood"][T]), -1)
    c.b(a[0] - .8, a[0] + 1.2, a[1], b[1], 1.75, 1.75, None, None, feed)
    c.b(0, 1, 26, 28.5, 0, 3.5, f, f, Wall("main", T))
    # The sty with its sloping roof.
    end = Wall("alt").r(1.25, 4, 0, 4.25, "base").r(1, 4.25, 4.25, 4.75, "alt", T).r(1, 1.25, 0, 4.25, "alt", T)
    side = Wall("alt").r(0, 99, 5.25, 5.75, "alt", T)
    for u in (3, 8.5, 14, 19.5):
        side.r(u, u + 2, 2.5, 3.75, "base").r(u - .25, u + 2.25, 2, 2.5, "alt", T)

    def lean(u, z, tone):
        return np.where(z / 4 < 5.75 + (u + .5) / 4 * .5, end(u, z, tone), -1)
    c.b(.5, 6, 3, 26, 0, 9, lean, None, None).b(.5, 6, 3, 26, 0, 5.75, None, side, None)

    def tin(p, q):
        out = np.full(p.shape, MATS["roof"][L])
        out[(q * 4 % 6).astype(int) == 0] = MATS["roof"][R]
        out[(p < .25) | (q < 2.75)] = MATS["roof"][T]
        return out
    c.surface(0, 6.75, 2.5, 26.5, lambda p, q: 5.75 + p * .5, tin)
    c.b(0, 28.5, 0, 1, 0, 3.5, f, f, Wall("main", T))
    c.b(0, 1, 1, 3, 0, 3.5, None, f, Wall("main", T))
    for x, y, d in ((22, 65, False), (32, 64, True), (37.5, 59, False)):
        pig(c, x, y, d)
    return c


FARM = [farmhouse, cattle_barns, hay_barn, silos, pig_pen]


# --- iron ore mine ---
def trestle(c, p0, p1, q0, q1, z0, z1, step=5, sides="LR", w=1.2, rows=()):
    """Steel legs with crosses along the two near sides (and the far ones, seen through), and along `rows` of their own."""
    n, m = max(int(round((p1 - p0) / step)), 1), max(int(round((q1 - q0) / step)), 1)
    rows = [[(a + (b - a) * k / n, u + (v - u) * k / n) for k in range(n + 1)] for a, u, b, v, n in rows]
    if "R" in sides:
        rows += [[(p1 - w, q0 + (q1 - q0 - w) * k / m) for k in range(m, -1, -1)], [(p0, q0 + (q1 - q0 - w) * k / m) for k in range(m, -1, -1)]]
    if "L" in sides:
        rows += [[(p0 + (p1 - p0 - w) * k / n, q1 - w) for k in range(n, -1, -1)], [(p0 + (p1 - p0 - w) * k / n, q0) for k in range(n, -1, -1)]]
    for row in rows:
        for a, b in zip(row, row[1:]):
            c.pipe([(a[0] + .5, a[1] + .5, z0 + 1), (b[0] + .5, b[1] + .5, z1 - .5)], .35).pipe([(a[0] + .5, a[1] + .5, z1 - .5), (b[0] + .5, b[1] + .5, z0 + 1)], .35)
            u, v = min(a[0], b[0]), min(a[1], b[1])
            c.b(u, max(a[0], b[0]) + w, v, max(a[1], b[1]) + w, z1 - .75, z1, "metal")
        for p, q in row:
            c.b(p, p + w, q, q + w, z0, z1, "metal")
    return c


def mill_wall(us, zs, extra=(), w=2.25, h=2.75, mat="alt", frame="pale"):
    f = Wall(mat).r(0, 99, 0, .5, mat, "other")
    for z in zs:
        for u in us:
            f.win(u, u + w, z, z + h, 2, 2, frame, True, wide=.25)
    for u0, u1, z0, z1 in extra:
        f.r(u0 - .5, u1 + .5, z0, z1 + .5, mat, "other").r(u0, u1, z0, z1, "metal").e(u0 + .5, u1, .75, .25, z0 + .25, z1 - .25, "metal", L).r(u0 - .5, u1 + .5, z1 + .5, z1 + .75, mat, T)
    return f


def iron_mine(stage):
    c = Works(stage, 128, 147, 147.75, 256)
    if stage == 2:  # the trestles alone, round their pits
        trestle(c, 73, 91, 47, 65, -7, 0, 4.5)
        trestle(c, 0, 0, 0, 0, -9.5, 0, sides="", rows=[(62.8, 23, 47, 23, 4), (47, 28.8, 47, 23, 1)])
        return trestle(c, 0, 0, 0, 0, -8, 0, sides="", rows=[(38.3, 77.3, 38.3, 52.5, 5), (38.3, 52.5, 21.5, 52.5, 4), (21.5, 64.3, 21.5, 52.5, 3)])
    # The ore bin.
    p, q = 73, 47
    trestle(c, p, p + 18, q, q + 18, -7, 0, 4.5)
    side = Wall("alt").e(3, 18, 3, .5, 0, 11.5, "alt", "other").r(0, 99, 10.75, 11.5, "alt", T).r(0, 99, 0, .75, "alt", "other").r(0, 99, 5.5, 6, "alt", "other")
    inner = Wall("main").e(3, 18, 3, .25, 0, 11.5, "main", "other").r(0, 99, 10.75, 11.5, "alt", T)
    c.b(p + 17, p + 17.25, q, q + 18, 0, 11.5, None, inner, None).b(p, p + 18, q + 17, q + 17.25, 0, 11.5, inner, None, None)

    def funnel(a, b):
        return 9 - np.minimum.reduce([a - p, p + 18 - a, b - q, q + 18 - b]) * 1.1
    c.surface(p + 1, p + 17, q + 1, q + 17, funnel, lambda a, b: np.where(np.minimum.reduce([a - p, p + 18 - a, b - q, q + 18 - b]) > 7.5, 1, np.where(np.abs(a - p - 9) > np.abs(b - q - 9), np.where(a > p + 9, MATS["main"][R], MATS["main"][T]), np.where(b > q + 9, MATS["main"][L], MATS["main"][T]))))
    c.b(p, p + 18, q, q + 18, 0, 11.5, side, side, None)
    c.rim_(p, p + 18, q, q + 18, 11, 11.75, .75, "alt")
    # The crusher house.
    p, q = 47, 11
    trestle(c, p, p + 6, q + 12, q + 19, -9.5, 0, 3.5, "R")
    left, right = mill_wall((2, 6, 10, 14), (6, 10)), mill_wall((2, 6, 10, 14), (2, 6, 10), ())
    right.win(8.5, 10.75, 14.5, 17.25, 2, 2, "pale", True, wide=.25)
    c.shell(p, p + 17, q, q + 19, 14, left, right, gr=6, inner=(left, right), floor=False)
    if not stage:
        c.pitched(p - .75, p + 17.75, q - .75, q + 19.75, 13.5, 6.75, "p", "roof")
        c.b(p + 6, p + 11, q + 8.5, q + 10.5, 19.5, 21.5, Wall("alt").e(.5, 5, 1, .5, 20, 21, "base"), "alt", "roof")
    # The sorting house on its trestle.
    p, q = 21.5, 52.5
    trestle(c, p, p + 18, q, q + 13, -8, 0, 4.5)
    left = mill_wall((1.5, 5.75, 10, 14.25), (7,), ((3, 5.25, .25, 4.25), (11.25, 13.5, .25, 4.25)))
    left.win(8, 10.25, 13, 15.75, 2, 2, "pale", True, wide=.25)
    right = mill_wall((1.75, 5.75, 9.75, 13.75, 17.75, 21.75, 25.75), (5.5, 9.5), ((4.25, 6.5, .25, 4), (20, 22.25, .25, 4), (24.25, 26.5, .25, 4)))
    c.shell(p, p + 18, q, q + 30, 14, left, right, gl=7, inner=(left, right), floor=False)
    if stage:
        return trusses(c, (q + 24, q + 18, q + 12, q + 6), [(p, 14), (p + 9, 21), (p + 18, 14)])
    c.pitched(p - .75, p + 18.75, q - .75, q + 30.75, 13.5, 7.75, "q", "roof")
    for k in (6, 14, 22):
        c.b(p + 8.25, p + 9.75, q + k, q + k + 3.5, 20, 22, "alt", Wall("alt").e(.5, 3.5, 1, .5, 20.5, 21.5, "base"), "roof")
    return c


IRONOREMINE = [iron_mine]


# --- oil wells: a nodding donkey in six positions ---
# Lower edge of the beam (head, tail), how much of its top shows, outlines of the head: left, right, top; the rope over it.
DONKEY = [
    ((28, 17.3), (45.5, 26), .9, [(23, 10), (25, 10), (27, 12), (25.8, 14), (25, 16.5), (25, 23.8), (22.6, 23.5), (21, 21.5), (21, 15), (22, 12)],
     [(27, 12), (30, 13), (30, 15.5), (28, 17.5), (27, 19), (27, 22), (25, 24), (25, 16.5), (25.8, 14)], [(23, 10), (24, 9), (26, 9.7), (30, 12), (30, 13), (27, 12), (25, 10)], [(24.7, 10.8), (24.2, 13), (23.5, 16)]),
    ((28, 21.2), (45.3, 25), 2, [(22, 14), (23, 14), (25, 15.5), (25.1, 22), (26, 26), (26, 28), (25, 28), (23, 26), (22, 23), (21, 20), (21, 17), (21.6, 15)],
     [(25, 15.5), (29, 17), (29, 21), (28, 23), (27, 25), (27, 27), (26, 28), (26, 26), (25.1, 22)], [(22, 13), (24, 13), (28.9, 16), (29, 17), (25, 15.5), (23, 14), (22, 14)], [(24.4, 14.9), (23.8, 16.5), (23.5, 18.5)]),
    ((28, 26), (45.3, 23), 3, [(21, 19), (23, 19.2), (25, 20.5), (25.2, 24), (26, 28), (27, 31), (27, 33), (26, 33), (24, 31.5), (22.5, 28.5), (21.7, 25), (21, 24)],
     [(25, 20.5), (29, 21), (29, 25), (28, 27), (28, 33), (27, 33), (27, 31), (26, 28), (25.2, 24)], [(21, 18), (24, 18), (28.5, 20), (29, 21), (25, 20.5), (23, 19.2), (21, 19)], [(23.8, 19.7), (23.5, 21)]),
    ((29, 29), (45.2, 20.8), 3.6, [(21, 22), (23, 22.2), (25, 23.3), (26, 24), (26.2, 27), (27, 31), (28, 34), (28, 35), (27, 35), (25, 34), (23.5, 32), (22, 28), (21.2, 25)],
     [(26, 24), (29, 24), (29, 35), (28, 35), (28, 34), (27, 31), (26.2, 27)], [(21, 21), (24, 20.3), (25, 20), (28, 21), (29, 24), (26, 24), (25, 23.3), (23, 22.2), (21, 22)], [(23.6, 22.6), (23.5, 24)]),
    ((30, 34.3), (45.5, 19.3), 4.2, [(21, 26.2), (23, 27), (26, 28), (26.5, 30), (27.5, 34), (29, 37), (29, 38), (28, 38), (26, 37), (23.6, 35), (22, 31), (21.2, 28.5)],
     [(26, 28), (29, 27.5), (29.3, 31), (30, 34), (30, 38), (29, 38), (29, 37), (27.5, 34), (26.5, 30)], [(21, 25.5), (22, 24.3), (25, 24), (28, 25.7), (29, 27.5), (26, 28), (23, 27), (21, 26.2)], [(23.5, 27.2), (23.5, 29)]),
    ((32.5, 41.5), (45.5, 17), 4.5, [(22, 33), (24, 33.6), (26, 34.7), (28, 35), (29, 37.3), (30.5, 40.5), (32, 43), (31, 43), (27, 41), (23.6, 38), (22, 35)],
     [(28, 35), (30.5, 33.8), (31, 36.5), (32, 39), (33, 41), (33, 43), (32, 43), (30.5, 40.5), (29, 37.3)], [(22, 32), (25, 30.2), (28, 31), (30.5, 33.8), (28, 35), (26, 34.7), (24, 33.6), (22, 33)], [(23.5, 33.5), (23.5, 35)])]


def donkey(position):
    def make(stage):
        c = Works(stage, 42, 40, 64)
        c.off = 1, 1  # read from the sheet, whose cells begin at 1
        head, tail, wide, left, right, top, rope = DONKEY[position]
        wide += .6 + (position == 5) * .5

        def leg(*points, w=2):
            """Angle iron: dark on the left, lighter on the right."""
            for off, tone in ((-w / 4, L), (w / 4, R)):
                c.stroke([(x + off, y) for x, y in points], w / 2, "metal", tone)
        leg((32, 12.3), (32, 23.6), (28, 31), (28, 45))
        c.poly([(31, 12.8), (32, 12), (33, 12.5), (33, 13), (32, 13.2)], "metal", T)
        leg((33, 39), (33, 45)), leg((35, 40), (35, 47)), leg((48, 38), (48, 46))
        for a, b in (((28.3, 44), (33, 39.5)), ((37.3, 41), (42, 49.5))):
            c.stroke([a, b], .7, "metal", L)
        # The tank with the counterweight.
        c.layer()
        side = Wall("wood").r(0, 99, 6.75, 7, "wood", T).r(0, 99, 5.75, 6, "wood", "other").e(2.5, 11, 3, .25, 0, 5.75, "wood", "other")
        c.b(0, 11, 0, 7.5, 0, 7.5, side, side, Wall("wood", T))
        c.b(1, 10, 1, 6.5, 7.5, 7.5, None, None, Wall("metal", T))
        c.poly([(28, 34.6), (29.5, 34.6), (43, 41.3), (43, 43.8), (28, 36.4)], "metal", L).stroke([(28, 34.7), (43, 42.1)], .5, "metal", T)
        for x, y in ((31.5, 37.6), (36, 39.8), (40, 41.8)):
            c.poly([(x, y), (x + .5, y + .25), (x + .5, y + .75), (x, y + .5)], "metal", T)
        # The beam, and the rods from it into the tank.
        (xa, ya), (xb, yb) = head, tail
        for x, y in ((44.5, 31), (38.6, 30)):
            c.stroke([(x, yb + (x - xb) * (yb - ya) / (xb - xa) - .5), (x, y)], .75, "soot")
        n = np.hypot(xb - xa, yb - ya)
        u, v = (yb - ya) / n, -(xb - xa) / n

        def at(s, t):
            return xa + (xb - xa) * s + u * t, ya + (yb - ya) * s + v * t

        def band(t0, t1, mat, tone, s0=0., s1=1.):
            c.poly([at(s0, t0), at(s1, t0), at(s1, t1), at(s0, t1)], mat, tone)
        band(0, 2.7, "metal", R)
        band(.65, 1.9, "wood", R, .02, .97)
        band(1.65, 1.9, "wood", L, .02, .97)
        for s in (.2, .4, .6, .8):
            band(.65, 1.9, "metal", R, s, s + .02)
        band(0, .25, "metal", L)
        band(2.7, 2.7 + wide, "metal", T)
        if wide > 1.5:
            band(3.3, 2.7 + wide - .75, "metal", R)
            for s in (.15, .35, .55, .75, .92):
                band(3.3, 2.7 + wide - .75, "metal", T, s, s + .025)
        # The post in front, with the bearing.
        x, y = at(.68, 2)
        leg((40, 16.3), (40, 26.5), (42, 31), (42, 52))
        c.poly([(39, 16.7), (40, 16), (41, 16.5), (41, 17), (40, 17.2)], "metal", T)
        # The head with the rope that runs over it.
        c.poly(left, "alt", L).poly(right, "alt", R).poly(top, "alt", T)
        c.stroke([left[2], *left[3:6]] if position < 5 else left[3:7], .25, "alt", T)
        c.stroke([*rope, (23.5, 53.75)], .85, "soot")
        c.poly([(22.75, 40.5), (24.25, 40.5), (24.25, 42.5), (22.75, 42.5)], "metal", L)
        return c
    return make


OILWELLS = [donkey(k) for k in range(6)]


# --- steel mill ---
STEEL = "industries/temperate/64/steelmill"


def brick_ribs(step=2.):
    """Sheeting with broad ribs."""
    return Wall("main").e(0, 99, step, step / 2, 0, 99, "main", "other").e(step / 2, 99, step, .25, 0, 99, "main", T)


def sign(f, u, z):
    """A window recess with a warning sign: the blue halves here, the yellow ones as final colour (`glaring`)."""
    f.r(u, u + 5, z - .5, z, "alt", T).r(u + 4, u + 5, z, z + 5, "alt", "other").r(u, u + 4, z, z + 4, "wood").r(u, u + 2, z + 2, z + 4, "brick", T).r(u + 2, u + 4, z, z + 2, "brick", T)
    return f


def glaring(c):
    c.dye(c.code == MATS["brick"][T], (232, 184, 16))
    c.code[c.code == MATS["brick"][T]] = MATS["wood"][R]
    return c


def smokestack(c, x, y, top, r=3., z0=0.):
    """x: its middle, y: where its foot is seen, top: where its upper rim is."""
    p, q = c.on(x, y)
    h = y - top - r / 2 + r / 2
    ring = y - top - 17
    f = Wall("alt").r(-99, 99, ring, ring + 3.5, "wood").r(-99, 99, ring + 3.25, ring + 3.5, "wood", T).r(-99, 99, ring - .25, ring, "alt", L).r(-99, 99, h - 1.25, h, "alt", T).r(-99, 99, h - 1.5, h - 1.25, "alt", L)
    for z in np.arange(ring - 6, 0, -6):
        f.r(-99, 99, z, z + .25, "alt", L)
    c.round(p, q, r, z0, h, f, None, ramp=(-.3, .35))
    c.ring(p, q, r, h, "alt", T, .6).hole(p, q, r - .6, h, "alt", L)
    return c


def converter(stage):
    """The hall with the converter, a store in front of it."""
    c = Works(stage, 67, 60, 80, 96)
    if stage == 2:
        c.floor(0, 28, 0, 24)
        inner = Wall("alt").r(0, 99, 0, .5, "alt", "other")
        c.b(28, 28.25, 0, 24, 0, 28, None, inner, None).b(0, 28, 24, 24.25, 0, 28, inner, None, None)
        c.b(26, 28.25, -.0, 1, 0, 28.5, Wall("alt").r(0, 9, 0, 2, "main"), "alt", Wall("alt", T))

        def ragged(u, z, tone):
            v, w = u / 4, z / 4
            top = 28 + np.where(v < 3, 0, np.where((v - 3) % 4 < 2, -6.5, 1.5)) + (v > 21) * 3
            f = Wall("alt").r(0, 99, 0, 2, "main").r(0, 99, 1.75, 2, "main", T).r(8, 9, 18, 23, "alt", "other").r(4, 9, 17.5, 18, "alt", T).r(16, 17, 18, 23, "alt", "other").r(12, 17, 17.5, 18, "alt", T)
            out = f(u, z, tone)
            out = np.where(w > top - .75, MATS["alt"][T], out)
            return np.where(w > top, -1, out)
        c.b(0, 2, 0, 24, 0, 33, None, ragged, None).b(0, 2, 0, 1, 0, 28, Wall("alt").r(0, 9, 0, 2, "main"), None, Wall("alt", T))
        p, q = c.on(33.5, 77)
        return c.layer().floor(p, p + 25.5, q, q + 14.5)
    c.floor(0, 28, 0, 24)
    spans = [(0, 14), (14, 28)]
    c.b(27.75, 28, 0, 24, 0, 30, None, ribs(Wall("alt"), 4, 24, 4, 0, 30, w=.25), None).b(0, 28, 23.75, 24, 0, 30, ribs(Wall("alt"), 4, 28, 4, 0, 30, w=.25), None, None)
    # The crane rail and its hook.
    c.b(2, 26, .5, 2, 28, 30, Wall("metal").r(0, 99, 0, .5, "metal", T), None, None)
    post = Wall("alt").r(0, 99, 0, 2, "main").r(0, 99, 1.75, 2, "main", T)
    c.b(26, 28, 0, 2, 0, 29, post, "alt", None).b(0, 2, 0, 2, 0, 29, post, "alt", None)
    face = brick_ribs()
    c.b(0, 28, 0, .25, 29, 40, hump_face(face, spans, 35.5, 4), None, None)
    c.b(0, 28, -.25, 0, 29, 29.75, Wall("main", L), None, None)
    wall = Wall("alt").r(0, 99, 0, 2, "main").r(0, 99, 1.75, 2, "main", T).r(0, 99, 34, 35.5, "main").e(1, 99, 2, .5, 34, 35.5, "main", "other").r(0, 99, 33.75, 34, "alt", "other")
    for u in range(3, 22, 4):
        wall.r(u, u + 2, 23.5, 33, "alt", "other").r(u, u + 2, 23, 23.5, "alt", T).r(u, u + .25, 23.5, 33, "metal", L)
    sign(wall, 4, 18), sign(wall, 12, 18)
    wall.r(3, 21, 7.75, 8, "alt", "other").r(3, 21, 8, 12.5, "wood").r(3, 3.75, 8, 12.5, "wood", "other").r(3, 21, 12, 12.5, "wood", T).e(6.5, 21, 3, .25, 8, 12, "wood", "other")
    c.b(0, 28, 0, 24, 0, 35.5, None, wall, None)
    humps(c, spans, -.5, 24.5, 35.5, 4, "q")
    # The converter itself, tilted towards us.
    c.layer()
    x, foot = 54.75, 53.25
    p, q = c.on(x, foot)
    c.turned(p, q, [(0, 6.5), (1, 8), (3, 9.2), (6, 9.7), (10, 9.6), (13, 8.9), (14.5, 8.2)], "metal", None, ramp=(-.62, .45))
    c.round(p, q, 8.3, 14.25, 15.25, "metal", None, ramp=(2, None)).round(p, q, 9.9, 7, 8, "metal", None, ramp=(-.62, .3))
    c.turned(p, q, [(15, 7.6), (18, 7.6), (20, 7), (21.5, 5.5), (22.5, 3)], "metal", "metal", ramp=(-.62, .45))
    c.round(p, q, 1.5, 21, 28.5, "metal", None, ramp=(-.2, .3))
    for k in (2, 4.5):
        c.round(p, q, np.interp(k, (0, 1, 3, 6), (6.5, 8, 9.2, 9.7)) + .1, k, k + .25, "metal", None, ramp=(2, None))
    u, v = (c.px + .5) / 4 - 50, (c.py + .5) / 4 - 47.6
    d = np.hypot(u / 3.3, v / 5)
    m = MATS["metal"]
    c._put(d < 1.15, np.float64(0) + 400, np.where((d > 1) & (u - v * .6 < 0), m[R], np.where(d > 1, m[T], m[L])))
    for a, b in ((57, 34.5), (59.5, 37)):  # reflections on the hood
        c.stroke([(a, b), (a + 2.4, b - .9)], .4, "metal", T)
    c.stroke([(48.5, 37.5), (51, 38.6), (54.5, 39), (58, 38.4)], .4, "metal", T)
    c.layer()
    for off, tone in ((.7, L), (-.5, T), (0, R)):
        c.stroke([(58.5, 43 + off), (65, 46.4 + off)], 1.6 if tone == R else 1.2, "metal", tone)
    c.stroke([(58.4, 42.2), (58.4, 44.4)], .5, "metal", T)
    if not stage:
        melt(c, STEEL, (1, 1), (46, 42, 8, 13), 1.8)
        # Red-hot slabs on their way out.
        a, b = (47, 64.8), (65, 55.8)
        c.stroke([a, b], 4, "base", L)
        for s in (-1.9, 1.9):
            c.stroke([(a[0], a[1] + s), (b[0], b[1] + s)], 1, "metal", T).stroke([(a[0], a[1] + s + .4), (b[0], b[1] + s + .4)], .5, "metal", L)
        flow(c, STEEL, (1, 1), [a, b], 1.9, lambda v: v[..., 0] > 200)
        for s in np.arange(.1, .98, .13):
            x, y = a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s
            gone = np.abs((c.px + .5) / 4 - x + ((c.py + .5) / 4 - y) * .6) < .25
            c.over[gone & (np.abs((c.py + .5) / 4 - y) < 2) & ((c.px + .5) / 4 > 47)] = 0
        # The near post covers its end.
        for x0, tone in ((65, L),):
            hide = (c.px >= x0 * 4) & (c.py > 45 * 4)
            c.over[hide] = 0
        c.poly([(65, 45), (67, 45), (67, 58), (65, 57)], "alt", L).poly([(65, 57), (67, 58), (67, 60), (65, 59)], "main", L)
    # The store.
    d = Works(stage, 34, 79, 80, 96)
    spans = [(0, 15.5), (15.5, 31)]
    left = Wall("alt").r(0, 99, 7.75, 8, "alt", T).r(0, 99, 0, .5, "base")

    def end(u, z, tone):
        return np.where(z >= 32, face(u, z, tone), left(u, z, tone))
    d.b(0, 31, 0, 15, 0, 22, hump_face(end, spans, 14, 3.5), None, None)
    right = Wall("alt").r(0, 99, 14, 15, "main", L).e(.5, 99, 2, 1, 14, 15, "main", R).r(0, 99, 0, .5, "base")
    for u in (1, 5, 9):
        right.win(u, u + 3, 4, 13, 1, 5, "pale", True, deep=1)
    d.b(0, 31, 0, 15, 0, 15, None, right, None)
    humps(d, spans, -.25, 15.5, 14.5, 3.5, "q")
    d.b(-.5, .5, -.25, 15.5, 14.25, 15.25, Wall("roof"), "roof", Wall("alt", T))
    if not stage:
        d.layer()
        smokestack(d, 29, 49.5, 28.5)
        smokestack(d, 21, 53.5, 32.5)
    ok = d.code != 0
    c.over[ok] = 0
    c.code[ok] = d.code[ok]
    return glaring(c)


def lattice(c, q0, q1, z0, z1, n=4):
    """Steel bracing in the wall at p = 0, painted brick red."""
    def bar(a, b, r=.55):
        c.pipe([(.5, a[0], a[1]), (.5, b[0], b[1])], r, "main")
    w = (q1 - q0) / n
    bar((q0, z1), (q1, z1), .7)
    bar((q0, z0 + .5), (q1, z0 + .5), .5)
    for k in range(n):
        a, b = q0 + w * k, q0 + w * (k + 1)
        bar((a, z0), (b, z1)), bar((a, z1), (b, z0)), bar((a, z0), (a, z1))
    return c


def rolling(stage):
    """The rolling mill: two bays, a wing in front, an office."""
    c = Works(stage, 94, 60, 80, 128)
    face = brick_ribs()
    c.floor(0, 47, 0, 26).floor(27, 47, -13, 0)
    wing, hall = [(-13, 0)], [(0, 13), (13, 26)]
    left = Wall("main").e(0, 99, 2, 1, 0, 99, "main", "other").e(1, 99, 2, .25, 0, 99, "main", T)

    def legs(places, z, sides="LR"):
        for p, q in places:
            c.b(p, p + 2, q, q + 2, 0, z, "main", "main", Wall("main", T))
    if stage == 2:
        legs([(45, -13), (45, -2), (27, -13), (27, -2)], 17)
        gable = hump_face(face, [(0, 13)], 22, 4)
        rim = hump_face(Wall("main", T), [(0, 13)], 22, 4)
        for p0 in (47, 27):
            c.b(p0, p0 + .25, -13, 0, 12, 27, None, lambda u, z, t: np.where((rim(u, z, t) >= 0) & (gable(u, z + 3, t) < 0), MATS["main"][T], gable(u, z, t)), None)
        for q in (-.25, -13):
            c.b(27, 47, q, q + .25, 16.5, 22, left, None, Wall("main", T))
        c.b(27, 47, -13, -12.5, 22, 22.5, "main", "same", Wall("main", T)).b(27, 47, -.5, 0, 22, 22.5, "main", "same", Wall("main", T))
        c.b(0, 2, 24, 26, 0, 16.5, "alt", "same", Wall("alt", T))
        lattice(c, 2, 24, 0, 14.5)
        c.b(0, 2, 0, 2, 0, 16.5, "alt", "same", Wall("alt", T))
        p, q = c.on(33, 63.5)
        return c.layer().floor(p, p + 22, q, q + 13.5)
    # Inside: the far posts, then the troughs with glowing steel.
    legs([(45, -13), (45, -2), (45, 11), (45, 24)], 17)
    if not stage:
        smokestack(c, 47, 43, 1.5)
        path = [(41, 43), (43.5, 42.8), (46, 45), (51, 46), (55, 47.8), (60, 51), (64, 53), (67, 53.5), (70, 53), (74, 50.7), (78, 48.4), (80, 46.3), (81.5, 44), (85, 43.4), (88.5, 44.6), (90, 46.5), (90.5, 50), (90, 53),
                (87, 55.6), (83, 57.8), (80, 58.5), (77, 58), (73.5, 56)]
        c.stroke([(x, y + 1.4) for x, y in path[3:11]], 8, "metal", L).stroke([(x, y + 1.2) for x, y in path[3:11]], 7.2, "base", L)
        c.stroke([(x, y + .5) for x, y in path[16:]], 5.4, "metal", L).stroke([(x, y + .4) for x, y in path[16:]], 4.6, "metal", R)
        c.stroke([(74, 55.6), (86, 49.6)], 1, "metal", L).stroke([(74, 55), (86, 49)], .5, "metal", R)
        c.stroke(path, 4, "metal", L).stroke(path, 3.4, "metal", R).stroke([(x + .3, y - .3) for x, y in path], 2.6, "metal", T).stroke(path, 2.2, "metal", L)
        u, v = (c.px + .5) / 4 - 80.5, (c.py + .5) / 4 - 42.2
        m = MATS["metal"]
        d = np.hypot(u / 6.6, v / 3.9)
        c.layer()._put(d < 1, np.float64(0), np.where(d > .85, m[L], m[R]))
        flow(c, STEEL, (98, 1), path, 1.7)
        melt(c, STEEL, (98, 1), (75, 37, 13, 9), 1.8, skip=((128, 0, 0), (64, 0, 0), (160, 0, 0), (60, 0, 0), (92, 0, 0)))
        for x, y in ((75.5, 38.5), (73.5, 41.5), (86.5, 47.5), (88.5, 49.5), (87.5, 52.5), (74.5, 47.5), (91.5, 57.5), (64.5, 55.5), (63.5, 58.5), (62.5, 60.5), (38.5, 42.5), (36.5, 44.5)):  # sparks
            u, v = (c.px + .5) / 4 - x, (c.py + .5) / 4 - y
            c.dye(np.abs(u) + np.abs(v) < .45, (252, 172, 0))
            c.dye(np.abs(u + .5) + np.abs(v + .5) < .3, (252, 104, 0))
    # Walls in front.
    c.layer()
    # Lattice first, the posts stand before it.
    c.b(0, 2, 24, 26, 0, 17, "alt", "same", Wall("alt", T))
    lattice(c, 2, 24, 0, 14.5)
    c.b(0, 2, 0, 2, 0, 17, Wall("alt").r(0, 9, 0, .5, "base"), Wall("alt").r(0, 9, 0, .5, "base"), Wall("alt", T))
    c.b(0, 47, 0, .25, 16, 22, left, None, None)
    c.b(0, 47, -.05, 0, 16, 16.5, Wall("main", L), None, None)
    c.b(0, .25, 0, 26, 16, 27, None, hump_face(face, hall, 22, 4), None).b(-.05, 0, 0, 26, 16, 16.4, None, Wall("main", L), None)
    legs([(27, -2)], 17)
    gable = Wall("main").e(0, 99, 2, 1, 0, 99, "main", "other").e(1, 99, 2, .25, 0, 99, "main", T)
    c.b(27, 27.25, -13, 0, 11.5, 27, None, hump_face(gable, [(0, 13)], 22, 4), None)
    c.b(27, 47, -13, -12.75, 16.5, 22, left, None, None).b(27, 47, -13.05, -13, 16.5, 17, Wall("main", L), None, None)
    legs([(27, -13)], 17), legs([(45, -13)], 17)
    if not stage:
        plate = Wall("wood").r(0, 2, 15.5, 17.5, "brick", T).r(2, 4, 13.5, 15.5, "brick", T)
        c.b(26.75, 27, -8.5, -4.5, 13.5, 17.5, None, plate, None)
    humps(c, hall, -.5, 47.5, 22, 4)
    humps(c, wing, 26.5, 47.5, 22, 4)
    if not stage:
        # Chimneys through the roof: only what rises above it.
        up = Works(stage, 94, 60, 80, 128)
        smokestack(up, 47, 43, 1.5)
        smokestack(up, 95, 24.5, 1.5)
        smokestack(up, 83, 30.5, 8.5)
        y = (up.py + .5) / 4
        x = (up.px + .5) / 4
        ok = (up.code != 0) & np.where(x < 60, y < 24.3, True)
        c.over[ok] = 0
        c.code[ok] = up.code[ok]
        # Bars cooling on their bed.
        c.layer()
        for x, y in ((50, 57.6), (50, 61.6), (47, 63.1), (44, 64.6), (41, 66.1)):
            for k in range(4):
                a = x + 2.5 + k * 6
                c.stroke([(a, y + (a - x) / 2 + .8), (a + 1.2, y + (a - x) / 2 + .2)], .6, "metal", L)
            c.stroke([(x, y), (x + 24, y + 12)], 1.2, "metal", L).stroke([(x, y - .2), (x + 24, y + 11.8)], .75, "metal", R).stroke([(x, y - .35), (x + 24, y + 11.65)], .3, "metal", T)
    # The office.
    d = Works(stage, 33, 64, 80, 128)
    front = brick_ribs().r(1.5, 20, 2.25, 5.75, "wood").r(1.5, 20, 5.25, 5.75, "wood", T).e(4.5, 20, 3, .25, 2.25, 5.25, "wood", R).r(1.5, 20, 2, 2.25, "main", R)
    d.b(0, 22, 0, 14, 0, 7, front, None, None).b(0, .25, 0, 14, 0, 12, None, hump_face(face, [(0, 14)], 6, 4), None)
    humps(d, [(0, 14)], -.25, 22.25, 6.75, 4)
    if not stage:
        d.layer()
        smokestack(d, 23, 49.5, 28.5)
    ok = d.code != 0
    c.over[ok] = 0
    c.code[ok] = d.code[ok]
    return glaring(c)


STEELMILL = [converter, rolling]
