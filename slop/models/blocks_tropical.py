"""Larger town buildings of the tropical climate: towers, church, flats. Units are pixels of the 1x sprite."""
import numpy as np
from housekit import L, MATS, R, T, House, Wall

NOTHING = Wall(None), Wall(None)


# --- two towers on a glass plinth, 1x2 tiles ---
def bay_tower(c, plan, z0, z1):
    """A tower with cut corners. plan: outline on the picture, against the clock from the left end of the front."""
    def band(f):
        return f.r(0, 99, z1 - 5, z1, "main").r(0, 99, z1 - .75, z1, "main", T).r(0, 99, z1 - 5, z1 - 4.75, "main", L)

    def front(n, pane, tone=None):
        f = Wall("alt")
        for z in np.arange(z0 + 1, z1 - 6, 7):
            for u in np.arange(1, n - 1, pane + 1):
                v = min(u + pane, n - .25)
                f.r(u, v, z, z + 6, "glass", tone).r(u, v, z + 5.75, z + 6, "alt", "other").r(u, v, z - .25, z, "alt", T)
                if pane > 2:
                    f.r(u + pane / 2, u + pane / 2 + .25, z, z + 5.75, "alt")
        return band(f)
    pts = [(x * 4, y * 4) for x, y in plan]
    corner = Wall("alt")
    for z in np.arange(z0 + 1, z1 - 6, 7):
        corner.r(.5, 1.5, z, z + 6, "glass")
    for k, (wall, tone) in enumerate(((band(corner), L), (front(13, 5), L), (front(10.5, 3.9, T), R))):
        (xa, ya), (xb, yb) = pts[k], pts[k + 1]
        c.wall(xa, ya, xb, yb, int(z0 * 4), int(z1 * 4), wall, tone)
    x, y = c.px + .5, c.py + .5 + (z1 - .75) * 4
    ok, rim = np.ones(x.shape, bool), np.zeros(x.shape, bool)
    for (xa, ya), (xb, yb) in zip(pts, pts[1:] + pts[:1]):
        d = -((xb - xa) * (y - ya) - (yb - ya) * (x - xa)) / np.hypot(xb - xa, yb - ya)
        ok &= d > -.5
        rim |= d < 1
    c._put(ok, np.float64(z1 * 4 - 3), np.where(rim, MATS["main"][T], MATS["roof"][T]))


def twin_towers(stage):
    c = House(stage, 33, 130, 135.75, 96)
    if stage == 2:
        c.floor(0, 16, 0, 46)
    else:
        for p, q in [(p, 0) for p in range(0, 21, 5)] + [(0, q) for q in range(0, 52, 5)] + [(20, q) for q in (10, 25, 40, 50)]:
            c.b(p, p + 1, q, q + 1, 0, 6, "main")
        if stage:
            c.floor(0, 16, 0, 46)
        glass = Wall("glass" if not stage else None).e(0, 60, 5, 1, 0, 6, "alt").r(0, 99, 1, 1.25, "alt")
        c.shell(.75, 16, .75, 46, 6, glass, glass, inner=NOTHING, floor=False)

    def grid(n):
        f = Wall("glass" if not stage else None)
        for z in (5.5, 12, 19):
            f.r(0, 99, z, z + 1, "alt").r(0, 99, z + .75, z + 1, "alt", T)
            if not stage:
                f.r(0, 99, z + 4.5, z + 4.75, "alt")
        return f.e(0, n, 5, 1, 5.5, 26, "alt").r(0, 99, 26, 27, "main").r(0, 99, 26.5, 27, "main", T)
    if stage < 2:
        c.b(0, 21, 0, 51, 5.5, 5.75, "alt", "alt", None)
        c.shell(0, 21, 0, 51, 27, grid(21), grid(51), inner=(grid(21), grid(51)), floor=False, z0=5.5)
    if stage:
        for x, y in ((21, 120), (33, 126), (53, 116), (73, 106), (41, 110), (61, 100)):
            c.put(x, y, 1, 1, 26.5, "alt", "same", Wall("alt", T))
        for x, y in ((44, 118), (65, 107)):
            c.put(x, y, 6, 6, 15, "main", "same", Wall("main", T))
            c.put(x, y - 1.5, 3, 3, 0, None, None, "base", z=15)
        return c
    c.floor(0, 21, 0, 51, 26.25, "roof")
    c.rim_(0, 21, 0, 51, 26, 27, .75, "main")
    bay_tower(c, [(48.25, 113.75), (50, 114.75), (63, 114.75), (74, 109.25), (74, 106.5), (71, 105), (56, 105), (48.25, 109)], 27, 101)
    bay_tower(c, [(28.25, 124), (30.25, 125), (43.25, 125), (53.75, 119.75), (53.75, 116.75), (51, 115.25), (36, 115.25), (28.25, 119.25)], 27, 74)
    c.layer()
    # Aerials on the towers, a pole on the roof between them.
    for x, y, n in ((66.25, 12, 4.5), (68.25, 11, 7), (70.25, 10, 5), (46.25, 49, 3), (48.25, 48, 6), (50.25, 47, 4), (57.75, 90.5, 14)):
        c.put(x, y, .25, .25, n, "main", "same", Wall("main", T))
    return c


N_1X2_TALLOFFICEBLOCK = [twin_towers]


# --- tower with a bay on every side ---
def dish(c):
    """The satellite dish of upstream's overlay: a bowl that looks to the upper left."""
    c.layer()
    x, y = (c.px + .5) / 4, (c.py + .5) / 4
    foot = (np.abs(x - 44) < .5 + (y - 31) * .15) & (y > 29) & (y < 34.5)
    c.dye(foot, (112, 112, 112)).dye(foot & (x > 44.1), (168, 168, 168))
    bowl = np.hypot(x - 44, y - 28.5) < 4.1
    inner = np.hypot((x - 43.3) * 1.15, (y - 28) * 1.1)
    c.dye(bowl, (100, 100, 100)).dye(bowl & (inner < 3.7), (200, 200, 200)).dye(bowl & (inner < 3.3), (148, 148, 148))
    c.dye(bowl & (inner < 3.3) & (x + y > 71.8), (180, 180, 180)).dye(bowl & (inner < 3.3) & (x + y > 73.6), (216, 216, 216))
    c.dye((np.abs(x - y - 15.2) < .2) & (x > 41) & (x < 43.6), (72, 72, 72)).dye(np.hypot(x - 41, y - 25.8) < .6, (232, 232, 232))


def cross_tower(stage):
    c = House(stage, 32, 120, 123)
    if stage == 2:
        return c.floor(0, 25, 0, 25).floor(8, 17, -2, 0).floor(-2, 0, 8, 17).floor(8, 17, 25, 27).floor(25, 27, 8, 17)

    def front(us, wide):
        f = Wall("alt")
        for z in [4 * k for k in range(13)] + [57.25, 60.75]:
            for u in us:
                f.glass(u, u + wide, z + 1, z + 4, 1, 1, None).r(u - .25, u + wide + .25, z + .75, z + 1, "alt", T).r(u + wide - .25, u + wide, z + 1, z + 4, "alt", "other")
        return bands(f)

    def bands(f):
        for z in (53, 64.75):
            f.r(0, 99, z, z + 4, "main").r(0, 99, z + 3.5, z + 4, "main", T).r(0, 99, z, z + .25, "main", L).r(0, 99, z + 1.75, z + 2, "main", L)
        return f
    wall, bay, side = front((1, 4.25, 19, 21.75), 2.25), front((1.25, 5.25), 2.5), bands(Wall("alt"))
    top = 68.75
    if stage:
        far = front((1, 4.25, 9.25, 13.25, 19, 21.75), 2.25)
        c.shell(0, 25, 0, 25, top, wall, wall, inner=(far, far), floor=False, mat="main")
        c.shell(8, 17, -2, 0, top, bay, side, inner=NOTHING, floor=False, mat="main")
        c.shell(-2, 0, 8, 17, top, side, bay, inner=NOTHING, floor=False, mat="main")
        for v in ((8, 17, 25, 27), (25, 27, 8, 17)):
            c.shell(*v, top, *NOTHING, inner=(side, side), floor=False, mat="main")
        for z in (0, 20, 40):
            c.floor(.5, 24.5, .5, 24.5, z)
        c.floor(.5, 24.5, .5, 24.5, 57).floor(8, 17, -1.5, .5, 57).floor(-1.5, .5, 8, 17, 57)
        c.b(8.5, 14.5, 8.5, 14.5, 57, 72, "main", "same", Wall("main", T))
        return c.floor(10, 13, 10, 13, 72)
    for v, a, b in (((0, 25, 0, 25), wall, wall), ((8, 17, -2, 0), bay, side), ((-2, 0, 8, 17), side, bay)):
        c.b(*v, 0, top, a, b, None)
    for v in ((0, 25, 0, 25), (8, 17, -2, 27), (-2, 27, 8, 17)):
        c.floor(*v, top - 1, "roof")
    # The parapet follows the outline.
    for p0, p1, q0, q1 in ((0, 9, 0, 1), (16, 25, 0, 1), (8, 17, -2, -1), (0, 9, 24, 25), (16, 25, 24, 25), (8, 17, 26, 27), (8, 9, -2, 1), (16, 17, -2, 1), (8, 9, 24, 27), (16, 17, 24, 27)):
        c.b(p0, p1, q0, q1, top - 1, top, "main", "same", Wall("main", T))
        c.b(q0, q1, p0, p1, top - 1, top, "main", "same", Wall("main", T))
    house = Wall("alt").glass(1.5, 3.5, 69, 72, 1, 1, None).glass(5, 7, 69, 72, 1, 1, None)
    lift = Wall("main").r(0, 99, 75.5, 76, "main", T).r(0, 99, 72.5, 72.75, "main", L)
    c.b(1.5, 9.5, 11, 20, top - 1, 72.5, house, house, None)
    c.b(1.5, 9.5, 11, 20, 72.5, 76, lift, lift, None)
    c.floor(1.5, 9.5, 11, 20, 75.25, "roof")
    c.rim_(1.5, 9.5, 11, 20, 75, 76, .75, "main")
    c.aircon(13, 5, top - 1, 3)
    c.b(18, 21, 14, 17, top - 1, top, "metal", "same", "glass")
    dish(c)
    return c


TALLOFFICEBLOCK = [cross_tower]


# --- church ---
class Arched(Wall):
    """A wall with round-headed openings (u0, u1, z0, z1, depth) in front of darkness."""

    def __init__(self, base, arches):
        super().__init__()
        self.ops, self.glazing, self.arches = base.ops, base.glazing, arches

    def __call__(self, u, z, tone):
        out = np.array(super().__call__(u, z, tone))
        v, w, alt = (u + .5) / 4, (z + .5) / 4, MATS["alt"]

        def hole(a, b, c, d, dv=0., dz=0.):
            r = (b - a) / 2
            x = np.abs(v - dv - (a + b) / 2)
            return (w >= c + dz) & (x < r) & (w - dz < d - r + np.sqrt(np.clip(r ** 2 - x ** 2, 0, None)))
        for a, b, c, d, deep in self.arches:
            out[hole(a - .25, b + .25, c, d + .25)] = alt[T if tone == R else R]
            inside = hole(a, b, c, d)
            out[inside] = alt[R if tone == L else L]
            out[inside & hole(a, b, c, d, -deep, deep / 2)] = MATS["base"][0]
            if c > .5:
                out[(w >= c - .5) & (w < c) & (v > a - .5) & (v < b + .5)] = alt[T]
        return out


def mission(stage):
    """A white church: arcade, upper storey, a curved gable with a bell opening and two little towers."""
    if stage:
        return None
    c = House(stage, 41, 59, 64)
    low = Arched(Wall("alt").r(0, 99, 0, .5, "alt", "other"), [(p, p + 5, 0, 6.75, 1.5) for p in (5, 11, 17, 23)])
    lowr = Arched(Wall("alt").r(0, 99, 0, .5, "alt", L), [(18, 20.75, 0, 5.75, .75)])
    c.b(0, 32, 0, 22, 0, 10, low, lowr, None)
    ledge = Wall("main").r(0, 99, 10, 10.25, "main", L)
    c.b(-.5, 32.5, -.5, 22.5, 10, 11, ledge, ledge, Wall("alt", T))
    up = Wall("alt")
    for u in (.25, 8.5, 22.5, 30.5):
        up.r(u, u + 1, 11, 21, "alt", R).r(u, u + .25, 11, 21, "alt", "other")
    up = Arched(up, [(4, 7, 14, 18.75, .75), (13, 17.5, 14, 20.25, 1), (24.5, 27.5, 14, 18.75, .75)])
    upr = Arched(Wall("alt").r(20.75, 21, 11, 21, "alt", L), [(17.5, 20, 14, 18.5, .75)])
    c.b(0, 32, 0, 22, 11, 21, up, upr, None)
    c.b(-.5, 32.5, -.5, 22.5, 20.75, 21.75, Wall("main").r(0, 99, 20.75, 21, "main", L), Wall("alt").r(0, 99, 20.75, 21, "alt", L), Wall("alt", T))
    c.rim_(0, 32, 0, 22, 21.5, 22.75, 1.25, "alt")
    c.floor(1.25, 30.75, 1.25, 20.75, 21.8, "roof")
    # The gable stands on the front wall. Heights along p.
    us = [4, 7, 9, 10.75, 12, 13, 17.5, 18.5, 19.75, 21.5, 23.5, 27]
    zs = [22.5, 24, 26.5, 29.5, 32, 33.25, 33.25, 32, 29.5, 26.5, 24, 22.5]
    bell = Arched(Wall("alt"), [(13.75, 16.75, 25, 30.5, 1)])

    def gable(u, z, tone):
        v, w = (u + .5) / 4, z / 4
        high = np.interp(v, us, zs, left=0, right=0)
        # The edge is as wide as the curve is steep, or it would break up.
        edge = .75 + .25 * np.abs(np.interp(v + .5, us, zs) - np.interp(v - .5, us, zs))
        out = np.where(w < high, bell(u, z, tone), -1)
        out[(w < high) & (w > high - edge)] = MATS["alt"][T]
        return out

    def behind(u, z, tone):
        return np.where(z / 4 < np.interp((u + .5) / 4, us, zs, left=0, right=0), MATS["alt"][R], -1)
    for k in range(8, 0, -1):
        c.wall(*c.at(128, k), *c.at(0, k), 88, 140, behind, L, "back")
    c.wall(*c.at(128, 0), *c.at(0, 0), 88, 140, gable, L, "back")

    def turret(p, q, w, z, ball):
        c.b(p, p + w, q, q + w, z, z + 3.5, "alt")
        c.b(p - .5, p + w + .5, q - .5, q + w + .5, z + 3.5, z + 4.25, "alt", "same", Wall("alt", T))
        x, y = c.at((p + w / 2) * 4, (q + w / 2) * 4)
        for k in range(int(ball * 4)):  # an onion, ring by ring
            t = k / ball / 4
            r = (w / 2 + .6) * np.sqrt(max(1 - (max(t - .25, 0) / .75) ** 1.6, .02)) * (.85 + .15 * min(t * 4, 1))
            c.tube(x / 4, y / 4, r, z + 4.25 + k / 4, z + 4.5 + k / 4, "alt", Wall("alt", T), (-.3, .75))
        a = w / 2 - .25
        c.b(p + a, p + a + .5, q + a, q + a + .5, z + 4 + ball, z + 7.5 + ball, "wood", "same", Wall("wood", T))
    turret(28.25, 0, 2.5, 22.75, 3.5)
    turret(2.25, 0, 2.5, 22.75, 3.5)
    c.b(13.5, 17, 0, 2.25, 33, 35.5, "alt", "same", Wall("alt", T))
    c.b(13.25, 17.25, -.25, 2.5, 35.5, 36.25, "alt", "same", Wall("alt", T))
    c.b(15, 15.5, .75, 1.25, 36.25, 43.5, "wood", "same", Wall("wood", T))
    c.b(13.75, 16.75, .75, 1.25, 40.5, 41.25, "wood", "same", Wall("wood", T))
    return c


CHURCHES = [mission]


# --- blocks of flats ---
def slab_flats(stage):
    """A tall block with a blind brick side."""
    c = House(stage, 24, 108, 112)
    if stage == 2:
        c.floor(0, 22, 0, 32)
        for p, q in ((0, 0), (0, 30), (20, 30)):
            c.b(p, p + 2, q, q + 2, 0, 10, "alt")
        c.b(0, 22, 30, 32, 8.25, 10, "alt", "same", Wall("alt", T))
        return c

    def windows(f, z, high):
        for u in (2, 7, 12, 17, 22, 27):
            f.r(u - .25, u + 4, z - .5, z, "alt", T).glass(u, u + 3, z, z + high, 2, 1, border=True).r(u + 3, u + 4, z, z + high, "wood").r(u + 3.75, u + 4, z, z + high, "wood", L)
            for k in np.arange(z + .75, z + high, 1):  # shutters
                f.r(u + 3, u + 3.75, k, k + .25, "wood", L)
        return f
    right = Wall("alt")
    for z in (6, 17, 28, 39, 50, 59):
        windows(right, z, 5)
    left = Wall("main")
    for z in (0, 22, 44):
        left.r(0, 99, z, z + 3.75, "wood").r(0, 99, z + 3.75, z + 4.25, "main", T).r(0, 99, z + 3.5, z + 3.75, "wood", T).r(0, 99, z, z + .25, "main", R)
        left.r(5.25, 6, z + 4.25, z + 8 if z < 40 else 99, "main", R).r(5.25, 5.5, z + 4.25, z + 8 if z < 40 else 99, "main", T)
    left.r(0, 99, 66, 66.75, "main", R)
    c.body(0, 22, 0, 32, 0, 67.75, left, right)
    if stage:
        c.floor(.5, 21.5, .5, 31.5, 34)
        for q in (6, 14, 22):
            c.b(.5, 21.5, q, q + 1.25, 66.5, 67.75, "alt", "same", Wall("alt", T))
        return c
    left = Wall("main").r(1.25, 2, 0, 80, "main", R).r(1.25, 1.5, 0, 80, "main", T).r(0, 99, 78, 78.75, "main", R)
    c.b(4, 18, 0, 31.5, 66.75, 79.75, left, windows(Wall("alt"), 72, 5), None)
    c.floor(4, 18, 0, 31.5, 78.75, "roof")
    c.rim_(4, 18, 0, 31.5, 78.75, 79.75, 1, "alt")
    c.b(9, 14, 20, 26, 78.75, 82, Wall("alt").r(1.5, 3.25, 0, 81.5, "wood", L), "alt", "roof")
    c.aircon(10, 8, 78.75, 2)
    c.mast(12, 24, 82, 88)
    return c


def balcony_flats(stage):
    """A stair tower with small windows, red balconies on every flat, blue posts round the roof."""
    c = House(stage, 33, 109, 112)
    if stage == 2:
        c.floor(0, 14, 0, 24).floor(14, 26, 5, 24).floor(18, 26, 0, 5)
        for p, q in ((0, 0), (24, 0), (0, 22)):
            c.b(p, p + 2, q, q + 2, 0, 10, "alt")
        c.b(6, 12, 2, 8, 0, 17, "main", "same", Wall("main", T))
        return c.floor(7.5, 10.5, 3.5, 6.5, 17)

    def doors(us):
        f = Wall("alt").r(0, 99, 0, .5, "alt", "other")
        for z in range(0, 45, 9):
            if z:
                f.r(0, 99, z, z + .25, "alt", "other")
            for u in us:
                for s, t in ((u, u + 1.75), (u + 2.5, u + 4.25)):
                    f.glass(s, t, z + 1.75, z + 8.25, 1, 2, "alt").r(s - .25, t + .25, z + 1.25, z + 1.75, "alt", T).r(t, t + .25, z + 1.75, z + 8.25, "alt", "other")
        return f

    def balconies(spots, floors):
        front = Wall("metal").r(0, 99, 0, 99, "metal")
        for z in floors:
            for along, a in spots:
                v, w, near = ((a, a + 7, -1.5, 0), (a + 7, -1.5, a, -1.5), (a, -1.5, a, 0)) if along == "p" else ((-1.5, 0, a, a + 7), (-1.5, a, -1.5, a + 7), (0, a, -1.5, a))
                c.b(*v, z, z + 1.75, front, "same", Wall("metal", L))
                c.rail(*near, z + 1.75, 2, 1)
                c.rail(*w, z + 1.75, 2, 1)
    tower, wing, right = doors((.75,)), doors((1.25,)), doors((1, 11, 19))
    for z in (4, 13, 22, 31, 40):
        tower.win(9.5, 12.5, z, z + 3.25, 2, 1, border=True, deep=.75, wide=.25)
    top = 45
    c.shell(0, 14, 0, 24, top, tower, right, inner=(doors((3, 9)), Wall(None)), floor=False)
    c.shell(18, 26, 0, 24, top, wing, Wall("alt"), inner=(doors((2,)), doors((4, 12))), floor=False)
    c.shell(14, 18, 5, 24, top, Wall("alt"), Wall(None), inner=(Wall("alt"), Wall(None)), floor=False)
    spots = [("p", 0), ("p", 18.5), ("q", .5), ("q", 10), ("q", 18)]
    stair = Wall("alt").win(5.5, 8.5, 49, 52.25, 2, 1, border=True, deep=.75, wide=.25)
    side = Wall("alt").glass(1.75, 3.5, 51, 57.5, 1, 2, "alt").glass(4.25, 6, 51, 57.5, 1, 2, "alt")
    if stage:
        c.floor(.5, 13.5, .5, 23.5, 20).floor(18.5, 25.5, .5, 23.5, 20).floor(13, 19, 5.5, 23.5, 20)
        c.floor(0, 14, 0, 24).floor(14, 26, 5, 24).floor(18, 26, 0, 5)
        c.shell(4, 14, 0, 8, 61.5, stair, side, inner=(Wall("alt"), Wall("alt")), floor=False, z0=43)
        balconies(spots, (9,))
        return c
    for v in ((0, 14, 0, 24), (18, 26, 0, 24), (14, 18, 5, 24)):
        c.floor(*v, top - 1, "roof")
    for v in ((0, 14, 0, 1), (18, 26, 0, 1), (14, 18, 5, 6), (18, 19, 0, 6), (13, 14, 0, 6), (0, 26, 23, 24), (0, 1, 0, 24), (25, 26, 0, 24)):
        c.b(*v, top - 1, top, "alt", "same", Wall("alt", T))
    for v in ((25.5, 23.5, 0, 23.5), (25.5, .25, 25.5, 23.5), (25.5, .25, 18.25, .25), (4, .25, 0, .25), (.25, 0, .25, 23.5)):
        c.rail(*v, top, 2.75, 2, "wood")
    c.b(4, 14, 0, 8, 44, 61.5, stair, side, None)
    c.floor(4, 14, 0, 8, 60.5, "roof")
    c.rim_(4, 14, 0, 8, 60.25, 61.5, 1, "alt")
    c.b(2.5, 4, .75, 7, 52, 54, "metal", "same", Wall("metal", L))
    c.rail(4, .75, 2.5, .75, 54, 2, 1)
    c.rail(2.5, .75, 2.5, 7, 54, 2, 1)
    balconies(spots, (9, 18, 27, 36))
    c.aircon(8, 14, 44, 2)
    c.b(17, 20, 14, 17, 44, 45, "metal", "same", "glass")
    return c


def gallery_flats(stage):
    """Long balconies in front and behind, blind walls at the ends."""
    c = House(stage, 36, 110, 112)
    if stage == 2:
        c.floor(0, 32, 0, 24)
        for p, q in ((14, 0), (30, 0), (30, 22), (14, 22), (0, 22), (0, 0)):
            c.b(p, p + 2, q, q + 2, 0, 9.5, "alt")
        return c.b(0, 2, 0, 24, 8, 9.5, "alt", "same", Wall("alt", T))
    end = Wall("main")
    for z in (5, 15, 25, 35.25):
        end.r(0, 99, z, z + .5, "main", T).r(0, 99, z - .25, z, "main", L)
    for u in (11, 21):
        end.r(u, u + .75, 0, 36, "main", L).r(u + .75, u + 1, 0, 36, "main", T)
    end.r(0, 99, 36.5, 38, "alt")
    left = Wall("alt").r(0, 99, 0, .75, "alt", "other")
    for z, high in ((1.5, 5), (13.5, 6.25), (26.5, 6.25)):
        for u, w in ((26, 3), (20, 5), (12, 3), (6, 5)):
            left.r(u - .25, u + w + .25, z, z + .5, "alt", T).glass(u, u + w - .75, z + .5, z + high, 1 if w == 3 else 2, 1, border=True).r(u + w - .75, u + w, z + .5, z + high, "alt", "other")
    c.body(0, 32, 0, 24, 0, 38, left, end)
    if stage:
        c.floor(.5, 31.5, .5, 23.5, 19)
        for p in (7, 14, 21):
            c.b(p, p + 1.25, .5, 23.5, 36.75, 38, "alt", "same", Wall("alt", T))
    else:
        c.b(12, 18, 9, 15, 37, 40.5, Wall("alt").r(1, 2.75, 0, 40, "wood", L), Wall("alt").r(1.5, 4.5, 38.5, 39.5, "metal", L), "roof")
        c.mast(15, 13, 40.5, 47)
        c.b(4, 7, 16, 19, 37, 38, "metal", "same", "glass")
        c.aircon(22, 8, 37, 2)
    for z in (10, 23):
        slab = Wall("alt").r(0, 99, z, z + 1, "main").r(0, 99, z + 1, z + 1.25, "alt", L)
        for q in (24, -4):
            c.b(0, 32, q, q + 4, z, z + 3.75, slab, slab, Wall("alt", T))
            if not stage:
                y = q + .25 if q < 0 else q + 3.75
                c.rail(31.75, y, .25, y, z + 3.75, 3.25, 1)
                c.rail(.25, q, .25, q + 4, z + 3.75, 3.25, 1)
    return c


def corner_flats(stage):
    """Three storeys, a red band above the second one."""
    c = House(stage, 32, 110, 112)
    if stage == 2:
        c.floor(0, 28, 0, 28)
        for p, q in ((0, 0), (26, 0), (0, 17), (0, 26), (26, 26)):
            c.b(p, p + 2, q, q + 2, 0, 9.5, "alt")
        return c.b(26, 28, 0, 28, 8, 9.5, "alt", "same", Wall("alt", T))

    def front(rows):
        f = Wall("alt").r(0, 99, 0, .75, "alt", "other")
        for us, z, high in rows:
            for u in us:
                f.win(u, u + 4, z, z + high, 2, 2, border=True, deep=1, wide=.25)
        return f.r(0, 99, 19, 21, "main").r(0, 99, 19, 19.25, "main", L).r(0, 99, 21, 21.75, "alt", T)
    left = front((((2, 7, 12, 22), 1.5, 6), ((2, 7, 12, 22), 11.25, 6.5), ((2, 7, 17, 22), 25.25, 6.5)))
    left.r(16.75, 21.25, 0, 7.75, "alt", "other").glass(17, 20.25, 0, 7.25, 2, 1, border=True).r(17, 20.25, 5, 5.25, "wood")
    right = front((((2, 7, 12, 17), 1.5, 6), ((7, 12, 17, 22), 11.25, 6.5), ((2, 7, 12, 17), 25.25, 6.5)))
    c.body(0, 28, 0, 28, 0, 38.25, left, right)
    if stage:
        c.floor(.5, 27.5, .5, 27.5, 21)
        for q in (8, 17):
            c.b(.5, 27.5, q, q + 1.25, 36.5, 37.75, "main", "same", Wall("main", T))
        return c

    def lift():
        return Wall("alt").r(0, 99, 45.25, 47.25, "main").r(0, 99, 45.25, 45.5, "main", L)
    c.b(4, 12, 11, 21, 37, 48, lift(), lift().r(3, 5, 0, 44.5, "wood", L).r(3.25, 4.75, 0, 44.25, "wood"), None)
    c.floor(4, 12, 11, 21, 47, "roof")
    c.rim_(4, 12, 11, 21, 47.25, 48, 1, "alt")
    c.aircon(20, 6, 37.25, 2)
    c.b(14, 17, 4, 7, 37.25, 38.25, "metal", "same", "glass")
    return c


FLATS = [slab_flats, balcony_flats, gallery_flats, corner_flats]
