"""Temperate town buildings for housekit. Measures come from tools/unroll.py; the unit is one pixel of the 1x sprite."""
import numpy as np
from housekit import L, MATS, R, T, House, Wall


def saw_roof(c, p0, p1, q0, q1, z, teeth, panes, rise, panel, frame="wood", fascia="metal", glass=None, foot=None):
    """Shed roofs one behind the other: they climb along p and drop back. `glass`: what fills the vertical side."""
    n = (p1 - p0) / teeth
    m = (q1 - q0) / panes

    def height(p, q):
        return z + rise * ((p - p0) / n % 1)

    def cover(p, q):
        a, b = (p - p0) % n, (q - q0) % m
        out = np.full(p.shape, -1 if c.stage else MATS[panel][T])
        out[(b < .5) | (b > m - .25)] = MATS[frame][L]
        out[b < .25] = MATS[frame][T]
        out[(a < .75) | (a > n - .75)] = MATS[frame][R]
        out[(a < .25) | (a > n - .5) | (q < q0 + .25) | (q > q1 - .25)] = MATS[frame][T]
        return out

    c.surface(p0, p1, q0, q1, height, cover)
    for k in range(teeth):
        a = p0 + n * (k + 1) - .05  # the high end of a tooth, seen from behind: only its side wall shows
        side = Wall(fascia)

        def wall(u, zz, tone, side=side):
            out = side(u, zz, tone)
            out[zz >= 4 * (z + rise * (u / 4 / n)) - 1] = -1
            return out
        c.wall(*c.at(int(4 * a), int(4 * q0)), *c.at(int(4 * (a - n) + .3), int(4 * q0)), int(4 * z) - 4, int(4 * (z + rise)), wall, L, "back")
        if glass and not c.stage:
            c.wall(*c.at(int(4 * a), int(4 * q0)), *c.at(int(4 * a), int(4 * q1)), int(4 * z), int(4 * (z + rise)) - 1, glass, R)


def office_bays(stage):
    """Two wings behind each other, narrow bays between piers."""
    c = House(stage, 33, 73, 74)

    def front(n, high, last=0):
        f = Wall("alt")
        for k in range(n):
            u = 4 * k + 1
            f.r(u + 2, u + 3, 0, high - 3, "alt", "other")
            for z in range(-6, int(high) - 12, 6):
                f.win(u, u + 3, z + 6.5, z + 10.25, 1, 2, deep=1)
                f.r(u, u + 2, z + 10.25, z + 10.5, "alt", "other")
        return f.r(0, 99, high - 3.75, high - 3.5, "alt", T)

    plan = [(0, 25, 0, 13), (7, 31, 13, 26)]
    if stage == 2:
        for p0, p1, q0, q1 in plan:
            c.floor(p0, p1, q0, q1)
        spots = [(p, 0) for p in range(0, 25, 4)] + [(0, q) for q in range(4, 13, 4)] + [(24, q) for q in (4, 8, 12)] + [(7, q) for q in (13, 17, 21, 25)]
        spots += [(p, 25) for p in range(11, 31, 4)] + [(30, q) for q in (13, 17, 21, 25)] + [(3, 12), (27, 13)]
        for p, q in spots:
            c.b(p, p + 1, q, q + 1, 0, 3, "alt")
            c.wire([(p + .5, q + .5, 3), (p + .5, q + .5, 4)])
        return c
    c.body(*plan[1], 0, 33, front(6, 33), front(3, 33), sides="Rlr")
    c.body(*plan[0], 0, 33, front(6, 33), front(3, 33), sides="LRr")
    # Where the wings overlap there is neither wall nor roof edge between them.
    c.body(25, 31, 13, 14, 0, 33, front(1, 33), front(1, 33), sides="L", roof=None, floor=False)
    c.rim_(0, 7, 12, 13, 32 if stage == 0 else 0, 33, sides="l")
    if stage == 0:
        c.aircon(12, 16, 32, 2)
        c.b(20, 25, 18, 22, 32, 35, Wall("alt").r(1, 2.25, .0, 34.25, "wood"), "alt", "roof")
        c.mast(22, 19, 35, 42)
        c.aircon(4, 4, 32, 1)
        c.b(15, 18, 5, 8, 32, 33, "metal", "metal", "glass")
    return c


def brick_office(stage):
    """Three storeys, two wide bays of brick per side, a flight of steps all round."""
    c = House(stage, 32, 73, 74)
    if stage == 2:
        c.fy -= 2
        c.fy += 2
        for k in range(3):
            c.rim_(-1 + k / 2, 25 - k / 2, -1 + k / 2, 25 - k / 2, k / 2, k / 2 + .5, 1.5)
        return c.floor(1, 23, 1, 23, 1)

    c.fy -= 4  # the steps reach one pixel further out than the walls
    for k in range(3):
        v = 1 - k * .33
        c.b(-v, 24 + v, -v, 24 + v, k, k + 1, "alt")
        c.b(-v, 24 + v, -v, 24 + v, k + .75, k + 1, Wall("alt", T))

    def bay(f, u, z, high, right, door=False):
        """A recess of brick with two windows; u..u+10 is its opening."""
        f.r(u, u + 10, z, z + high, "main").r(u + 8, u + 10, z, z + high, "main", "other")
        f.r(u, u + 10, z, z + 1.25, "alt", T).r(u, u + 10, z, z + .25, "alt")
        if door:
            f.r(u, u + 6, z, z + high, "main").r(u + 6, u + 10, z, z + high, "main", "other").r(u + 6, u + 10, z, z + 1, "alt", T)
            f.glass(u + 6.5, u + 9, z + 1, z + 6, 2, 1, "wood", tone=L)
            f.r(u, u + 6, z, z + 1, "main", "other").r(u + 1.5, u + 4.5, z + 3, z + 5, "metal").r(u + 1.75, u + 4.25, z + 3.25, z + 4.75, "metal", T)
            return
        f.win(u, u + 4.25, z + 1.25, z + 6.5, 3, 3, sill=0, deep=.75, border=True)
        f.win(u + 5, u + 8, z + 1.25, z + 6.5, 2, 3, sill=0, deep=.75, border=True)
        f.r(u, u + 8, z + 6.5, z + 7, "alt").r(u, u + 8, z + 6.75, z + 7, "alt", T)

    left, right = Wall("alt"), Wall("alt")
    for f, side in ((left, 0), (right, 1)):
        for k, z in enumerate((3, 14, 24)):
            for u in (1, 13):
                bay(f, u, z, 9 if k == 0 else 8.5, side, side == 1 and k == 0 and u == 1)
        for z in (12.75, 23):
            f.band(z, .75)
        if stage == 0:
            for z in (34, 36, 38):
                f.r(0, 99, z - .5, z + .5, "metal").r(0, 99, z + .25, z + .5, "metal", T)
    c.body(0, 24, 0, 24, 3, 40, left, right, floor=False)
    if stage:
        c.floor(0, 24, 0, 24, 3)
    else:
        c.aircon(15, 4, 39, 2)
        c.aircon(4, 17, 39, 1)
        c.b(9, 15, 13, 18, 39, 42, Wall("alt").r(1, 2.5, 0, 41.5, "wood"), "alt", "roof")
        c.mast(17, 19, 39, 47)
        c.mast(19, 17, 39, 45)
    return c


def studio(stage):
    """A workshop with sheds on its roof and a flight of steps to its door."""
    c = House(stage, 32, 68, 74)
    if stage == 2:
        c.floor(6, 11, -7, 0)
        return c.footing(0, 22, 0, 22)
    left = Wall("alt")
    for k in range(5):
        left.win(2 + 4 * k + (k == 0) * -.5, 5.75 + 4 * k, 16, 20, 2, 1, wall="alt", border=True)
    left.r(12, 20, 4, 10, "main", L).r(12, 20, 9.5, 10, "main", R).r(19.25, 20, 4, 10, "main", "other").r(12, 20, 4, 4.25, "main", T)
    for z in (5.5, 7, 8.5):
        left.r(12, 19.25, z, z + .25, "main", R)
    left.r(5, 11, 3, 10, "alt", R).r(5, 8, 3, 9.5, "main", L).r(5.5, 7.75, 3, 9, "wood").r(6, 7.25, 5.5, 8.5, "glass").r(5, 11, 3, 3.5, "alt", T)
    left.r(5, 11, 9.75, 10, "alt", T)
    right = Wall("alt")
    right.r(2, 21, 5, 19, "alt", L)
    right.glass(1.5, 21, 5, 18.5, 1, 1, None)
    for u in range(4, 21, 4):
        right.r(u, u + .75, 5, 19, "alt", L).r(u + .75, u + 1, 5, 19, "alt", R)
    for z in (9.5, 14):
        right.r(1.5, 21, z, z + .25, "wood")
        right.glazing.append(len(right.ops) - 1)
    right.r(1.5, 21, 18.5, 19, "alt", L)
    right.glass(1, 21, .5, 2.75, 10, 1, "alt", False)
    for u in range(4, 21, 4):
        right.r(u, u + 1, .5, 2.75, "alt", L)
    c.body(0, 22, 0, 22, 0, 23, left, right, roof=None, rim=0, inner=(Wall("alt"), Wall("alt").r(3, 9, 6, 14, None).r(13, 19, 6, 14, None)))
    saw_roof(c, 0, 22, 0, 22, 23.5, 3, 5, 3, "alt")
    c.b(-.25, 0, 0, 22, 23, 23.75, "metal")
    # The terrace on the right with its two brick posts.
    c.b(-2, 0, 0, 22.5, 5, 6, "alt")
    c.rail(-1.75, 3, -1.75, 20, 6, 1.75, 2.5)
    for q in (.5, 20.5):
        c.b(-3, -2, q, q + 1, 5, 20, "main")
        c.b(-3, 0, q, q + 1, 19, 20, "main")
    if stage:
        return c.floor(6, 11, -7, 0)
    # Steps: they climb to the door in the left wall.
    for k in range(8):
        c.b(6, 11, -9 + k, 0, k * .42, (k + 1) * .42, "main")
    c.b(5.5, 6, -9, 0, 0, .25, "main")
    for p in (5.75, 11):
        c.wire([(p, -9, 2.5), (p, 0, 6)], "metal", R)
        for k in range(0, 10, 3):
            c.wire([(p, -9 + k, .4 * k), (p, -9 + k, 2.5 + .39 * k)], "metal", L)
    return c


def glasshouse(stage):
    """A glass block that hangs over its plinth, round brick balconies behind it."""
    c = House(stage, 24, 68, 74)
    if stage == 2:
        return c.footing(0, 18, 0, 26, 3)

    def grid(high, z0, first=0):
        f = Wall("glass" if stage == 0 else None)
        f.e(first, 60, 4, .75, 0, 99, "wood")
        for z in np.arange(z0, 60, 8):
            f.r(0, 60, z, z + .5, "wood").r(0, 60, z + .25, z + .5, "wood", T)
        if stage == 0:
            for z in np.arange(z0 + 4, 60, 8):
                f.r(0, 60, z, z + .25, "wood")
        return f
    # Plinth and what stands on it.
    if stage == 0:
        for k in range(4):
            c.tube(9.5, 56.5, 8.5, 8 * k + .5, 8 * k + 6, Wall("main").r(-99, 99, 0, 8 * k + 1.5, "main", L), Wall("main", T))
            c.tube(9.5, 56.5, 7.5, 8 * k + 6, 8 * k + 6.25, "main", Wall("main", L) if k > 5 else Wall("main", T))
    c.body(0, 18, 0, 26, 0, 8, Wall("alt"), Wall("alt"), roof=Wall("alt", T), rim=0, drop=0, inner=(Wall("alt"), Wall("alt")))
    g = grid(8, 8)
    c.body(0, 14, 0, 26, 8, 17, g, g, roof=None, rim=0, floor=False)
    c.body(-8, 14, 0, 29, 16.5, 33, grid(33, 16.5), grid(33, 16.5), mat="wood", roof=None, rim=0, floor=False)
    c.rim_(-8, 14, 0, 29, 16.5, 17, .75, "wood")
    saw_roof(c, -10, 14, -1, 31, 33.5, 3, 4, 3.5, "glass", fascia="glass" if stage == 0 else None, glass=Wall("glass"))
    c.rim_(-10, 14, -1, 31, 33, 33.75, .5, "wood")
    return c


OFFICEBLOCKS = [office_bays, brick_office, studio, glasshouse]


# Tall office blocks.

def stair_towers(stage, mat, low):
    """A block with narrow bays and a round stair tower on its corner. `low`: height of the front right part."""
    high = low + 7.5 if mat == "alt" else low
    c = House(stage, 34 if mat == "alt" else 33, 116.5, 123)

    def front(top):
        f = Wall("alt")
        for u in (7, 11, 15):
            f.r(u + 2, u + 3, 7, top - 2, "alt", "other")
            for z in np.arange(9.5, top - 4, 6):
                f.win(u, u + 3, z, z + 4, 1, 2, deep=1)
                f.r(u, u + 2, z + 4, z + 4.25, "alt", "other")
        for u in (7, 11, 15):
            f.win(u, u + 3, 2.5, 6, 3, 1, deep=.5, frame="alt")
        return f.r(0, 99, top - 1.5, top - 1.25, "alt", L).r(0, 6, 0, 99, None)  # the tower stands in the corner

    def tower(top):
        """Ribbon windows round the stairs, balcony slabs between them."""
        x, y = 34 - (c.fx < 134), 112
        c.z -= 40  # it stands in front of everything
        glass = Wall("glass").e(-9, 40, 2, .25, 0, 99, "wood") if stage == 0 else None

        def ring(px, py, tone, z=0):
            e = np.hypot((px + .5 - x * 4) / 24, (py + .5 + ring.z * 4 - y * 4) / 12)
            return np.where(e > (.72 if stage else 0), MATS[mat][T], -1)
        for z in np.arange(-3, top - 3, 6):
            if glass:
                c.tube(x, y, 5.75, max(z + 4, 0), min(z + 7, top), glass, None, (-.45, .6))
            ring.z = hi = min(z + 10, top)
            c.tube(x, y, 6, z + 7, hi, mat, ring if hi < top or stage == 2 else None)
            if stage:  # the inside of the far half
                d = (c.px + .5 - x * 4) / 19
                back = np.floor(y * 4 - 9.5 * np.sqrt(np.clip(1 - d ** 2, 0, 1)) + .5) - 1 - c.py
                c._put((np.abs(d) < 1) & (back >= 4 * z + 28) & (back < 4 * hi), back, np.where(d < 0, MATS["alt"][R], MATS["alt"][L]))
        if stage < 2:
            c.tube(x, y, 6, top, top, None, Wall(mat, T))
            c.tube(x, y, 5, top, top + 1, mat, Wall(mat, T))
        c.b(4.5, 6.5, .5, 1.5, 0, top, mat)

    if stage == 2:
        c.floor(0, 19, 0, 19)
        for p, q in ((18, 0), (0, 18), (18, 18)):
            c.b(p, p + 1, q, q + 1, 0, 10, "alt")
            c.wire([(p + .5, q + .5, 10), (p + .5, q + .5, 11.5)])
        c.b(1, 6.5, 1, 6.5, 5, 28, "alt", "same", "base")  # the shaft behind the stairs
        tower(31)
        return c
    c.body(0, 19, 0, 19, 0, low, front(low), front(low))
    if high > low:
        c.body(4, 19, 0, 9, low if stage else low - 1, high, front(high), Wall("alt"), floor=False, sides="LRlr")
    if stage == 0:
        # A canopy over the shops.
        c.b(-1.5, 0, 6, 22, 6.5, 7.75, "main")
        c.b(6, 22, -1.5, 0, 6.5, 7.75, "main")
        c.aircon(7, 13, low - 1, 2)
        c.b(13, 16, 12, 15, low - 1, low + 1.5, "alt", "alt", "roof")
        c.mast(12, 16.5, low - 1, low + 9)
        if high > low:
            c.aircon(12, 3, high - 1, 1)
    else:
        c.b(-1.5, 0, 6, 22, 6.5, 7.75, "main")
        c.b(6, 22, -1.5, 0, 6.5, 7.75, "main")
    tower(72)
    return c


def stilt_tray(c, p1, q1, tops, legs, thin, cut=3, top=18):
    """Concrete trays on legs. The front corner is cut off."""
    def outline(z, o=0):
        x, y = c.fx, c.fy
        def at(p, q):
            return c.at(p * 4, q * 4)
        return [at(cut + o, o), at(p1 - o, o), at(p1 - o, q1 - o), at(o, q1 - o), at(o, cut + o)]
    for z in tops:
        def lip(x, y, tone):
            u, v = x - c.fx, 2 * (c.fy - y)
            p, q = (v - u) / 8, (v + u) / 8
            inside = (p > .75) & (q > .75) & (p < p1 - .75) & (q < q1 - .75) & (p + q > cut + 1)
            return np.where(inside, -1, MATS["main"][T])
        c.prism(outline(z), 4 * z - 12, 4 * z, "main", None)
        c.polygon(outline(z), 4 * z, lip)
        c.b(p1 - 1, p1 - .75, .75, q1 - .75, z - 3, z, None, "main", None)
        c.b(.75, p1 - .75, q1 - .75, q1, z - 3, z, "main", None, None)
        c.polygon(outline(z, .75), 4 * z - 10, Wall("metal", L))
    for p, q in legs:
        c.b(p, p + 3, q, q + 3, 0, tops[-1] - 3, "main")
    for p, q in thin:
        c.b(p, p + 1, q, q + 1, 4, top, "main")


def stilts(stage):
    """A slab of flats on two concrete trays, a lift shaft in front of it."""
    c = House(stage, 30, 121, 123)
    legs = [(0, 0), (12.5, 0), (18.5, 0), (0, 6), (0, 18), (0, 24.5), (18.5, 24)]
    thin = [(4, -.25), (8, -.25), (13.5, -.25), (17, -.25), (-.25, 4), (-.25, 12), (-.25, 20), (-.25, 24)]
    c.b(5, 19, 5, 24, 0, 9, "alt", "same", None)
    stilt_tray(c, 24, 28, (19, 12), legs, thin, top=21.5 if stage < 2 else 23)
    if stage == 2:
        return c

    def front(units, shaft):
        f = Wall("main")
        for u in units:
            if u == shaft:
                continue
            f.r(u, u + 3, 21, 67, "metal").r(u + 2, u + 3, 21, 67, "alt", "other").r(u + 3, u + 4, 21, 67, "alt").r(u + 3.75, u + 4, 21, 67, "alt", R)
            for z in np.arange(20, 66, 6):
                f.r(u, u + 2, z, z + 3.5, "metal").r(u, u + 2, z + 3.25, z + 3.5, "metal", T).r(u, u + 2, z + 1.5, z + 1.75, "main")
                f.glass(u, u + 2, z + 3.5, z + 6, 1, 1, None).r(u, u + 2, z + 5.75, z + 6, "metal", L)
        f.r(0, 3, 21, 67, "main").r(2, 3, 21, 67, "alt").r(2, 2.25, 21, 67, "alt", "other")
        return f.r(0, 99, 67, 67.25, "main", L).r(0, 99, 20, 21.25, "main").r(0, 99, 21, 21.25, "main", T)

    c.body(0, 24, 0, 32, 20, 71, front((3, 7, 11, 15, 19), 11), front(range(3, 31, 4), 0), "main", roof="roof", floor=False)
    c.b(9, 10.5, -3, 0, 19, 71.5, "alt", Wall("alt").e(.75, 3, .75, .25, 0, 70, "alt", L) if stage == 0 else "alt")
    c.b(8.5, 11, -3.5, 1, 68, 72, "main")
    if stage == 0:
        for q in (6, 13, 23):
            c.aircon(8, q, 70, 2)
        c.b(12, 17, 16, 21, 70, 73.5, Wall("main").r(1, 2.25, 0, 72.5, "metal"), "main", "roof")
        c.mast(18, 26, 70, 79)
    else:
        for z in np.arange(26, 68, 12):  # floors, seen through the windows
            c.floor(1, 23, 1, 31, z, "metal", L)
    return c


def glass_octagon(stage):
    """A glass tower with cut corners, two pillars with a pierced wall in front of it."""
    c = House(stage, 38, 116, 123)
    legs = [(0, 0), (0, 7), (0, 17), (8, 0), (18, 0)]
    stilt_tray(c, 28, 21, (11,), legs, [(-.25, 5), (-.25, 12), (6, -.25)], top=14 if stage < 2 else 16)
    c.b(6, 24, 5, 19, 0, 8, "alt", "same", None)
    pillars = ((19.5, -5.5), (7.5, -5.5))
    if stage == 2:
        for p, q in pillars:
            c.floor(p, p + 5, q, q + 3)
        return c

    def plan(points, fy):
        return [(x * 4, y * 4 + fy) for x, y in points]
    zero = 100.5  # the glass starts 14 above the ground
    body = plan([(41, 14), (32, 14), (10, 3), (10, 2), (26, -6), (36, -6), (57, 5), (57, 6)], zero * 4)

    def bars(k):
        def face(u, z, tone):
            f = Wall("glass" if stage == 0 else None)
            if k == 0:
                if stage == 0:
                    f.r(0, 1.5, 0, 99, "glass", L).r(7, 9, 0, 99, "glass", T)
                f.r(0, .75, 0, 99, "wood", L).r(8.5, 9, 0, 99, "wood", R)
            else:
                f.e(0, 60, 5.25, .75, 0, 99, "wood")
            for zz in range(14, 80, 7):
                f.r(0, 60, zz, zz + .75, "wood").r(0, 60, zz + .5, zz + .75, "wood", T)
                if stage == 0 and k:
                    f.r(0, 60, zz + 3.5, zz + 3.75, "wood")
            return f(u, z, tone)
        return face
    if stage:
        for z in range(14, 73, 7):
            c.polygon(body, 4 * z, Wall("metal", L))
            for (xa, ya), (xb, yb) in zip(body, body[1:] + body[:1]):
                c.line([(xa, ya, 4 * z + 1), (xb, yb, 4 * z + 1)], "wood", T if ya < 360 else R, 2)
    for k, ((xa, ya), (xb, yb)) in enumerate(zip(body, body[1:] + body[:1])):
        if xa > xb:
            slope = (yb - ya) / (xa - xb)
            c.wall(xb, yb, xa, ya, 56, 284, bars(k), L if slope < -.2 else R, "back" if slope < -.2 else None)
    if stage == 0:
        c.polygon(body, 284, "roof")
    ring = body + body[:1]
    for (xa, ya), (xb, yb) in zip(ring, ring[1:]):
        c.line([(xa, ya, 285), (xb, yb, 285)], "wood", T, 2)
        if stage:
            c.line([(xa, ya, 312), (xb, yb, 312)], "wood", R, 2)
    poles = [(10, 2.5), (15, 0), (20, -3), (26, -6), (36, -6), (46.5, -.5), (52, 2.5), (57, 5.5), (52, 8.5), (46.5, 11), (41, 14), (32, 14), (26.7, 11.5), (17, 6.5)]
    for x, y in poles:
        x, y = min(x, 56.5) * 4, y * 4 + zero * 4
        c.wall(x, y, x + 2, y, 284, 312 if stage == 0 else 326, "wood", R if x > 80 else L)
        c.wall(x, y, x + 2, y, 310 if stage == 0 else 324, 312 if stage == 0 else 326, Wall("wood", T), R)
    if stage == 0:
        # The turret on the roof.
        top = plan([(38, 8), (29, 8), (22, 4.5), (22, 3), (28, 0), (32, 0), (41, 4.5), (41, 6.5)], (zero + 4) * 4)
        for k, ((xa, ya), (xb, yb)) in enumerate(zip(top, top[1:] + top[:1])):
            if xa > xb:
                slope = (yb - ya) / (xa - xb)

                def face(u, z, tone, k=k):
                    f = Wall("glass")
                    if k == 0:
                        f.r(0, 1.5, 0, 200, "glass", L).r(6, 9, 0, 200, "glass", T)
                    f.e(0, 40, 6.25, .5, 0, 200, "wood")
                    for zz in range(70, 96, 7):
                        f.r(0, 40, zz, zz + .5, "wood").r(0, 40, zz + .25, zz + .5, "wood", T).r(0, 40, zz + 3.5, zz + 3.75, "wood")
                    f.r(0, 40, 92, 95.5, "wood").r(0, 40, 95.25, 95.5, "wood", T).r(0, 40, 93.5, 93.75, "wood", L)
                    return f(u, z, tone)
                c.wall(xb, yb, xa, ya, 280, 382, face, L if slope < -.2 else R, "back" if slope < -.2 else None)
        c.polygon(top, 382, "roof")
        for (xa, ya), (xb, yb) in zip(top, top[1:] + top[:1]):
            c.line([(xa, ya, 383), (xb, yb, 383)], "wood", T)
        for x, y in ((22, 3.7), (30, 0), (38.5, 7.5), (40.5, 5)):
            x, y = x * 4, (y + zero + 4) * 4
            c.wall(x, y, x + 2, y, 382, 410, "wood", L if x < 100 else R)
    # The wall with its openings stands on two pillars. Beams stick out at both ends.
    for p, q in pillars:
        c.b(p, p + 5, q, q + 3, 0, 20.5, "steel")

    def pierced(u, z, tone):
        u, z = u / 4 + 8, z / 4
        out = Wall("alt")(u * 4, z * 4, tone)
        rise = 5.5 * np.sqrt(np.clip(1 - ((u - 16) / 8) ** 2, 0, 1))
        out[z > 68.5 + rise] = -1
        out[(z > 67.75 + rise) & (z <= 68.5 + rise)] = MATS["alt"][T if tone != L else L]
        for k in range(5):
            a = 62.5 - 10.5 * k
            inside = (np.abs(u - 16) < 4) & (z > a) & (z < a + 2.5 + 3.5 * np.sqrt(np.clip(1 - ((u - 16) / 4) ** 2, 0, 1)))
            if k == 4:
                inside = (np.abs(u - 16) < 4) & (z < a + 2.5 + 3.5 * np.sqrt(np.clip(1 - ((u - 16) / 4) ** 2, 0, 1)))
            else:
                out[(np.abs(u - 16) < 4) & (z > a - .75) & (z <= a)] = MATS["alt"][T]
            out[inside] = -1
            out[inside & (u > 19) & (z > a)] = MATS["alt"][R]
        return out
    fx0, fy0 = c.at(24 * 4, -5 * 4)
    fx1, fy1 = c.at(8 * 4, -5 * 4)
    for q in np.arange(-4, -5.01, -.25):  # some thickness, with its light edge on the right
        x0, y0 = c.at(24 * 4, int(q * 4))
        x1, y1 = c.at(8 * 4, int(q * 4))
        c.wall(x0, y0, x1, y1, 80, 296, pierced if q <= -5 else lambda u, z, t: np.where(pierced(u, z, t) >= 0, MATS["alt"][R], -1), L, "back")
    for k in range(4):
        z = 66.5 - 10.5 * k
        for a, b, m in ((24, 28, 0), (4, 8, 1)):
            for i in range(4):
                w = i * .5
                lo, hi = (a + i, a + i + 1) if not m else (b - i - 1, b - i)
                c.b(lo, hi, -5, -4, z - 3 + w, z + .5 - w, "alt")
    return c


TALLOFFICEBLOCK = [lambda s: stair_towers(s, "alt", 55), lambda s: stair_towers(s, "main", 60.5), stilts, glass_octagon]


# Modern offices.

def capsule(c, x, y, mat, porthole, high=9):
    """A living cell: a box with one round window. x, y: its lowest corner on the picture."""
    c.layer()

    def end(u, z, tone):
        f = Wall(mat).r(0, 8, high - .25, high, mat, T).r(0, .25, 0, high, mat, T if tone == R else R)(u, z, tone)
        u, z = u / 4 + .125, z / 4 + .125
        ring = np.hypot(u - 4, z - 4.5) < 3
        glass = np.hypot(u - (3.7 if tone == R else 3.7), z - 4.2) < 2.6
        f[ring] = MATS[mat][L if tone == R else R]
        f[ring & (z - 4.5 < -(u - 4) * .9 - .4)] = MATS[mat][T]
        f[ring & glass] = MATS["glass"][tone]
        f[ring & glass & (np.abs(u - 3.7) < .13)] = MATS["steel"][tone]
        return f
    side = Wall(mat).r(0, 10, high - .25, high, mat, T).r(3.25, 3.5, 0, high, mat, "other").r(6.75, 7, 0, high, mat, "other")
    side.r(4, 6.25, 5.5, 7, mat, "other").e(4.25, 6.25, .5, .25, 5.75, 6.75, mat)
    if porthole == R:
        c.put(x, y, 10, 8, high, side, end, Wall(mat, T))
    else:
        c.put(x, y, 8, 10, high, end, side, Wall(mat, T))


def spire(c, x0, x, x1, peak, foot):
    """A shaft with a slanting top: highest at its front edge, a red band along the cut."""
    c.layer()

    def face(away, width):
        def f(u, z, tone):
            out = Wall("wood")
            for k in range(0, 100, 6):
                out.r(0, 9, k, k + .25, "wood", L if tone == R else R)
            out.r(0, .25, 0, 99, "wood", T)
            out = out(u, z, tone)
            top = 4 * (foot - peak) - (u + .5) * away
            out[z > top - 26] = MATS["main"][tone]
            out[z > top - 2.5] = MATS["main"][T if tone == R else R]
            out[z > top] = -1
            return out
        return f
    f = c.fy
    c.wall(x0 * 4, foot * 4 - (x - x0) * 2, x * 4, foot * 4, 0, 500, face(1.7, x - x0), L, "back")
    c.wall(x * 4, foot * 4, x1 * 4, foot * 4 - (x1 - x) * 2, 0, 500, face(1.3, x1 - x), R)
    c.fy = f


def capsules(stage):
    """Living cells stacked round two shafts, on a concrete table."""
    c = House(stage, 29, 145, 148)
    lobby = Wall("glass").e(0, 30, 2.5, .5, 0, 20, "wood").r(0, 30, 6, 6.25, "wood").r(0, 30, 0, .5, "wood")
    c.b(6, 19, 6, 25, 0, 13, lobby)
    for x, y in ((7, 132), (13, 135), (26, 141), (32, 143), (38, 141), (51, 137), (57, 136)):
        c.put(x, y, 3, 3, 16 if x > 50 else 12.5, Wall("alt").r(0, .25, 0, 13, "alt", R), Wall("alt").r(0, .25, 0, 13, "alt", T), None)
    c.b(0, 25, 0, 31, 12.5, 18.5, Wall("alt").r(0, 40, 18.25, 18.5, "alt", T).r(0, 40, 12.5, 12.75, "alt", R), Wall("alt").r(0, 40, 18.25, 18.5, "alt", T), Wall("alt", T))
    c.b(.75, 24.25, .75, 30.25, 18.5, 19.75, "wood")
    edge = Wall("alt").r(0, 40, 23.75, 24, "alt", T)
    c.b(0, 25, 0, 31, 19.75, 24, edge, edge, Wall("alt", T))
    if stage == 2:
        return c.rim_(0, 25, 0, 31, 23.75, 24.5, .5)
    spire(c, 15, 21, 26, 37, 112)
    spire(c, 31, 37, 42, 22, 104)
    if stage == 1:
        for y in (75, 83):
            c.strip(23.5, y, 31, y + 3.75, [MATS["wood"][T]] * 3 + [MATS["wood"][L]] * 8)
        cells = [(26, 116, "alt", R), (40, 116, "alt", R), (33, 107.5, "alt", R)]
    else:
        cells = [(51, 71, "alt", R), (51, 82, "alt", R), (51, 93, "alt", R), (25, 72, "alt", L), (21, 79.5, "alt", L), (37, 78, "alt", L),
                 (48, 72, "main", R), (30, 70, "main", R), (17, 95, "alt", L), (17, 104.5, "alt", L), (28, 96, "alt", L), (37, 98, "alt", L),
                 (30, 87, "alt", R), (48, 90, "main", R), (43, 106, "alt", R), (40, 116, "alt", R), (26, 116, "alt", R), (33, 107.5, "alt", R)]
    for cell in cells:
        capsule(c, *cell)
    if stage == 0:
        for x, y in ((29, 57), (47, 59)):  # hatches
            c.layer().put(x, y, 2.5, 2.5, .75, "steel")
    return c


def glass_column(stage):
    """A round glass tower hung between two masts."""
    c = House(stage, 32, 140, 148)
    if stage == 2:
        return c

    def mast(x, foot, top, step, collars):
        c.layer()
        pipe = Wall("wood").r(.25, .75, 0, 200, "wood", T)
        c.tube(x, foot - 1.25, 2.5, 0, foot - 1.25 - step, pipe, Wall("wood", T), (-.35, None))
        c.tube(x, foot - 1.25, 1.5, foot - 1.25 - step, foot - 1.25 - top, pipe, Wall("wood", T), (-.35, None))
        for y in collars:
            c.tube(x, foot - 1.25, 3.5, foot - 1.25 - y - 1.75, foot - 1.25 - y, Wall("wood").r(-9, 9, foot - 1.25 - y - .25, foot, "wood", T), Wall("wood", L), (-.35, None))
        for z in np.arange(4, foot - step - 4, 5):  # rungs
            c.tube(x, foot - 1.25, 2.55, z, z + .25, "wood", None, (.5, None))
    mast(16.5, 126, 9.5, 36.5, (59, 69, 90, 100))
    if stage == 0:
        c.layer()
        wall = Wall("glass").r(4.5, 5.25, 0, 100, "glass", T).r(-1.9, -1.4, 0, 100, "steel", L).r(2.6, 2.85, 0, 100, "steel").r(-6, -5.75, 0, 100, "steel", L).r(6.8, 7.05, 0, 100, "steel")
        for z in range(8, 84, 8):
            wall.r(-99, 99, z - .25, z + .25, "steel", L).r(-99, 99, z - 4, z - 3.75, "steel")
        for z in (16, 48, 64):
            wall.r(-99, 99, z - 1.25, z + 1.25, "steel").r(-99, 99, z + 1, z + 1.25, "steel", T).r(-99, 99, z - 1.25, z - 1, "steel", L)
        c.tube(30.5, 123, 7.5, 0, 78, wall, None, (-.25, None))
        c.tube(30.5, 123, 9.5, 78.5, 81.5, Wall("steel").r(-99, 99, 81.25, 82, "steel", T), Wall("steel", T), (-.3, None))
        c.tube(30.5, 123, 8.75, 81.5, 81.5, None, "roof")
        c.tube(30.5, 123, 1.5, 81.5, 83.5, "wood", Wall("wood", T))
        for y in (61, 77, 108):
            c.strip(34, y, 44, y + 5, [MATS["wood"][T]] * 3 + [MATS["wood"][R]] * 2 + [MATS["wood"][L]] * 4)
        red = [MATS["metal"][T], MATS["metal"][R], MATS["metal"][L]]
        c.strip(18, 24.5, 30.5, 39.5, red)
        c.strip(30.5, 39.5, 45, 36.5, red)
        c.strip(18, 21.75, 45, 35.5, [MATS["wood"][T]] * 3 + [MATS["wood"][R]] * 2 + [MATS["wood"][L]] * 3)
    mast(46.5, 141, 24.5, 51.5, (74, 84, 105, 116))
    return c


MODERNOFFICE = [capsules, glass_column]


# Statues.

def plinth(c, x, y, dp, dq, panel):
    """A stone block with a moulded foot and cap and framed panels."""
    def face(n):
        f = Wall("alt").r(1, n - 1, 1.75, 5, panel, None if panel != "alt" else L).r(1, 1.25, 1.75, 5, "alt", "other")
        return f.r(1, n - 1, 1.5, 1.75, "alt", T).r(1, n - 1, 5, 5.25, "alt", L).r(1.75, n - 1.75, 2.5, 4.25, panel).r(1.75, n - 1.75, 4.25, 4.5, panel, L)
    c.put(x, y, dp, dq, .75, "alt", "same", Wall("alt", T))
    c.put(x, y - .5, dp - .5, dq - .5, 6, face(dp - .5), face(dq - .5), Wall("alt", T))
    for k in range(3):
        o = (.25, .5, 0)[k]
        c.put(x, y - 5.75 - k * .5 - o, dp - o, dq - o, .75, "alt", "same", Wall("alt", T))
    c.put(x, y - 7.5 - 1, dp - 2.5, dq - 2.5, .75, "alt", "same", Wall("alt", T))


def rider(stage):
    """A bronze horseman with his sabre raised, a ring of posts round him."""
    c = House(stage, 32, 47, 47)
    rows = {3: (33,), 5: (31, 34), 7: (29, 35), 9: (28, 36), 54: (28, 36), 56: (30, 35), 58: (31, 34), 60: (33,)}
    spots = [(x, y) for x, ys in rows.items() for y in ys]
    spots += [(23, 43), (25, 44), (27, 45), (30, 46), (33, 46), (36, 45), (38, 44), (40, 43), (42, 42), (23, 21), (25, 20), (27, 19), (30, 18), (38, 19), (40, 21)]

    def posts(some):
        for x, y in some:
            c.put(x + .5, y, .5, .5, 3.25, "main")
            c.put(x + .5, y - 3.1, .75, .75, .75, Wall("main", R), Wall("main", T), Wall("main", T))
    posts([s for s in spots if s[1] < 25])
    c.layer()
    plinth(c, 35, 37, 10, 6, "alt")
    c.layer()
    posts([s for s in spots if s[1] >= 25])
    c.figure([
        [(28.6, 17), (27.2, 17.8), (26.2, 19.6), (26.6, 20.4), (27.8, 19.2), (29, 18.8)],  # tail
        [(31.5, 19), (33.8, 18.8), (33.4, 21), (34.2, 22.2), (34, 23.4), (32.8, 23.4), (32.9, 22.2), (32, 21)],  # legs
        [(35.4, 16.6), (38, 16.6), (38.8, 18.2), (38.2, 20.4), (37.4, 20.2), (37.8, 18.5), (35.6, 18.4)],
        [(28, 18.6), (28.6, 16.8), (30.5, 15.8), (33, 15.6), (35, 14), (36.6, 15), (36.4, 17.4), (34.6, 19.2), (31.5, 20.2), (29.2, 20.6)],  # body
        [(28.8, 19.2), (31.6, 19.4), (31.2, 21.4), (32, 22.8), (31.8, 24.4), (30.5, 24.4), (30.5, 22.8), (29.4, 21.4)],
        [(34.4, 17.6), (36.6, 18.6), (37, 20), (35.8, 21.8), (35, 21.4), (35.9, 20), (34.2, 19.4)],
        [(34.4, 15.2), (35.4, 12.6), (36.4, 11.4), (36.9, 12.2), (39.3, 14.2), (38.9, 15.4), (37.4, 14.8), (36.8, 16.6)],  # neck and head
        [(30.8, 15.2), (32.8, 15.2), (33.2, 17.4), (32.8, 19.8), (33.4, 20.4), (31.6, 20.2), (31.9, 17.4)],  # the rider's leg
        [(30, 15.8), (29.9, 12.2), (30.9, 11), (32.5, 11), (33, 13), (32.7, 15.9)],
        [(32, 11.2), (34.1, 10.2), (34.8, 8.8), (35.5, 9.2), (34.8, 11), (32.6, 12.6)],  # arm
        [(30.7, 9.4), (31.6, 8.8), (32.6, 9.4), (32.5, 10.8), (31.5, 11.4), (30.8, 10.8)],
        [(29.7, 9.6), (30.6, 8.4), (31.4, 7.8), (32.4, 8.3), (33.5, 9.4), (31.6, 9.2)],  # hat
    ])
    c.layer().strip(35, 9.6, 35.25, 9.5, [])
    code = np.full(c.px.shape, -1)
    sabre = (c.py < 38) & (c.py >= 16) & (np.abs(c.px + .5 - 141 - (38 - c.py) * .06) < 1.1)
    code[sabre] = MATS["metal"][T]
    code[sabre & (c.px < 141)] = MATS["metal"][R]
    c._put(sabre, 0, code)
    return c


WATER = [(32, 68, 112), (36, 72, 116), (40, 76, 120), (44, 80, 124), (48, 84, 128)]  # these colours move in the game
SPRAY = [(72, 100, 144), (100, 132, 168), (216, 244, 252), (96, 128, 164), (68, 96, 140)]


def fountain(stage):
    """A round basin with a jet of water."""
    c = House(stage, 32, 47, 47)
    x, y = 31, 31.75

    def ring(px, py, tone):
        e = np.hypot((px + .5 - x * 4) / 58, (py + .5 + 8 - y * 4) / 29)
        return np.where(e > .86, np.where(e > .97, MATS["alt"][R], MATS["alt"][T]), -1)
    c.tube(x, y, 14.5, 0, 2, Wall("alt").e(-22, 22, 3, .25, 0, 1.75, "alt", L).r(-99, 99, 1.5, 1.75, "alt", L), ring, (-.55, None))
    # The inside of the far edge.
    d = (c.px + .5 - x * 4) / 50
    top = y * 4 - 8 - 25 * np.sqrt(np.clip(1 - d ** 2, 0, 1))
    c._put((np.abs(d) < 1) & (c.py >= top - 2) & (c.code == 0) & (c.py < top + 5) & (c.py < y * 4 - 6), 0, np.where(d < 0, MATS["alt"][R], MATS["alt"][L]))
    e = np.hypot(d, (c.py + .5 - y * 4 + 4) / 24.5)
    pool = (e < 1) & (c.py > top + 5) & (c.code == 0)
    # Rings of ripples: neighbouring colours of the moving part of the palette run outwards.
    wobble = np.sin(c.px * .55 + c.py * 1.3) * .5 + np.sin(c.px * .21 - c.py * .9) * .8
    ripple = np.floor(e * 26 + wobble)
    c.dye(pool, (28, 68, 140))
    for k in range(5):
        c.dye(pool & (ripple % 7 == k), WATER[4 - k])
    dash = (c.px // 3 * 7 + ripple.astype(int) * 13) % 23
    for k in range(5):
        c.dye(pool & (dash == k * 4) & (ripple % 3 == 0) & (e > .25), SPRAY[k])
    c.layer()
    c.tube(x + .5, y, 2.25, 0, .75, "alt", Wall("alt", T))
    c.tube(x + .5, y - .5, 1.25, .5, 5, "alt", Wall("alt", T))
    c.tube(x + .5, y - .5, 1.75, 5, 6, "alt", Wall("alt", T))
    solid = c.code != 0
    c.over[(c.z > -1000) & solid] = 0
    # The jet, then drops on their way down.
    jx, foot = x + .5, y - 7
    for k in range(int(foot * 4) - 44):
        yy, wide = int(foot * 4) - k, 1 if k > 34 else 2
        for i in range(-wide, wide):
            c.over[yy, int(jx * 4) + i] = (*SPRAY[(k // 3 + (i == -wide)) % 5], 255)
    for k, reach in enumerate((-7.5, -5.5, -4, -2.5, 2.5, 4, 5.5, 7.5)):
        for t in np.arange(.08, 1, .055):
            px_, py_ = jx + reach * t, foot - 12.5 + (13.5 - abs(reach) * .2) * t ** 2 - 2.2 * np.sin(t * np.pi)
            i, j = int(py_ * 4), int(px_ * 4)
            n = int(round(t / .055)) + k * 2
            if n % 5 < 3 and 0 <= i < c.h - 1:
                c.over[i:i + (2 if t > .4 else 1), j:j + 2 - n % 2] = (*SPRAY[n % 5], 255)
    return c


def statesman(stage):
    """A bronze figure in a long coat and a hat, stone bollards with chains round it."""
    c = House(stage, 32, 47, 47)
    groups = [[(26, 22), (38, 22)], [(10, 29), (4, 33), (10, 36)], [(54, 29), (60, 33), (54, 36)], [(26, 44), (32, 47), (38, 44)]]

    def bollards(group, chain=True):
        for x, y in group:
            c.layer()
            c.put(x, y, 2, 2, 4.5, Wall("main").r(0, .25, 0, 9, "main", R), Wall("main").r(0, .25, 0, 9, "main", T), None)
            c.put(x, y - 4.25, 2, 2, .75, Wall("main", R), Wall("main", T), Wall("main", T))
            c.put(x, y - 5.5, 1, 1, .75, "main", "same", Wall("main", T))
        if chain:
            for (xa, ya), (xb, yb) in zip(group, group[1:]):
                n = int(abs(xb - xa) * 4)
                for k in range(n):
                    t = k / n
                    px_, py_ = xa + (xb - xa) * t, ya + (yb - ya) * t - 4 + 5 * t * (1 - t)
                    if abs(px_ - xa) > 1.8 and abs(px_ - xb) > 1.8:
                        i, j = int(py_ * 4), int(px_ * 4)
                        c.code[i:i + 2, j] = MATS["metal"][R if k % 3 else T], MATS["metal"][L]
    bollards(groups[0], False)
    c.layer()
    plinth(c, 33, 37, 10, 6, "main")
    c.figure([
        [(29.9, 17.5), (31.6, 17.5), (31.7, 24.2), (31.9, 25.2), (28.9, 25.2), (30, 23.8)],  # legs and shoes
        [(31.7, 17.5), (33.7, 17.5), (33.6, 24.2), (34, 25.2), (31.7, 25.6), (31.9, 24)],
        [(28.4, 10.6), (30, 9.2), (31.6, 9), (31, 13), (30.2, 19.2), (28.4, 18), (28, 15)],  # coat
        [(31.2, 9), (33.6, 9.2), (35.2, 11), (35.4, 15), (35, 19), (33.2, 19.4), (32.2, 15)],
        [(30.7, 9), (32.6, 9), (32.9, 13), (32.4, 17.8), (31, 17.8), (30.6, 13)],
        [(34.2, 10.4), (35.6, 12), (36.6, 14.4), (35.6, 16.6), (34.4, 16.4), (35.2, 14.4), (33.8, 12.4)],  # arms
        [(28.8, 10.4), (29.8, 11), (29.2, 13.6), (30.6, 15.2), (30.2, 16.2), (28.2, 14.6), (27.8, 12.6)],
        [(30.4, 5.6), (33.2, 5.4), (33.2, 7.8), (32.4, 9.2), (31, 9.2), (30.4, 7.8)],  # head
        [(29.3, 5.2), (34.2, 5), (34.3, 5.7), (29.4, 5.9)],
        [(30.1, 2.2), (33.2, 2), (33.4, 5.2), (30.2, 5.4)],  # hat
    ], light=1, dark=2)
    c.layer()
    for g in groups[1:]:
        bollards(g)
    return c


STATUES = [rider, fountain, statesman]


# Shopping mall and stadiums, two by two tiles.

CROWD = [(70, 45, 28), (52, 32, 20), (98, 74, 55), (116, 112, 108), (88, 62, 42), (38, 22, 12), (132, 116, 100), (60, 60, 64)]
SHIRTS = [(184, 32, 184), (44, 204, 72), (200, 24, 24), (44, 200, 200), (72, 104, 200), (212, 104, 40), (228, 228, 228), (24, 24, 160), (232, 200, 40),
          (212, 116, 124), (112, 40, 180), (20, 20, 20), (120, 200, 60)]
SEAT = 99  # a surface that people will sit on
FACES = [(212, 156, 116), (176, 116, 80), (236, 188, 148), (120, 76, 48)]


def crowd(c, where, rng, dx=.5, row=6):
    """People on seats: rows that follow the stand, every person a head over a shirt. dx: slope of the rows on the picture."""
    line = c.py - np.floor(c.px * dx).astype(int)
    k = line // row
    seat = (c.px + k * 3) // 4
    who = (seat * 7919 + k * 104729) % 100003
    tint = np.random.default_rng(int(rng.integers(1 << 30))).integers(0, 1 << 20, 100003)[who]
    u, v = (c.px + k * 3) % 4, line % row
    palette = np.array(CROWD + SHIRTS)
    shirt = palette[np.where(tint % 10 < 6, tint // 16 % len(CROWD), len(CROWD) + tint // 16 % len(SHIRTS))]
    body = np.where((u == 3)[..., None], shirt * .62, shirt)
    out = np.where((v < 2)[..., None], np.array([34, 22, 14]), body)
    face = np.array(FACES)[tint // 512 % len(FACES)]
    head = (v < 3) & (v > 0) & (u > 0) & (u < 3)
    out = np.where(head[..., None], face, out)
    hair = (v == 0) & (u > 0) & (u < 3)
    out = np.where(hair[..., None], np.array(CROWD)[tint // 4096 % 6] * .6, out)
    empty = tint % 23 == 0
    out = np.where(empty[..., None], np.array([60, 44, 32]), out)
    where = where & (c.over[..., 3] == 0)
    c.over[where] = np.dstack([out, np.full(where.shape, 255)]).astype(np.uint8)[where]


def paste(c, x, y, picture, z=4):
    """Pixels of the 1x overlay kept as they are, every one a lamp of a board."""
    for i, row in enumerate(picture):
        for j, rgb in enumerate(row):
            if rgb is not None:
                a, b = int((y + i) * 4), int((x + j) * 4)
                c.over[a:a + 4, b:b + 4] = (*(np.array(rgb) // 2 if max(rgb) < 200 else rgb), 255)
                c.over[a:a + 3, b:b + 3] = (*rgb, 255)


def small_overlay(sheet, x, y, w, h):
    from pathlib import Path
    from PIL import Image
    a = np.asarray(Image.open(Path(__file__).resolve().parents[2] / f"graphics/towns/temperate/64/{sheet}").convert("RGBA"))[y:y + h, x:x + w]
    return [[tuple(int(k) for k in v[:3]) if v[3] else None for v in r] for r in a]


def mall(stage):
    """A shopping centre under one large glass roof, two planted yards in front."""
    c = House(stage, 64, 88, 88.75, 128)
    blocks = [(42, 60, 4, 60), (4, 60, 42, 60), (22, 60, 23, 60), (4, 22, 4, 26)]
    if stage:
        c.floor(42, 60, 4, 60).floor(4, 60, 42, 60).floor(4, 22, 4, 26)
        for p, q, w in ((57, 57, 3), (39, 39, 3), (39, 4, 3), (57, 4, 1), (48, 4, 1), (57, 20, 1), (57, 38, 1), (42, 17, 1), (42, 28, 1), (4, 39, 3), (4, 57, 1),
                        (40, 57, 1), (22, 57, 1), (20, 42, 1), (4, 4, 3), (12, 4, 1), (21, 4, 1), (4, 25, 1), (20, 23, 3)):
            c.b(p, p + w, q, q + w, 0, 8, Wall("alt").r(0, .25, 0, 9, "alt", R))
        return c

    def height(p, q):
        return np.minimum(np.minimum(8.5 + .36 * (q - 3), 8.5 + .62 * (p - 3)), np.minimum(8.5 + .47 * (61.5 - q), 8.5 + 1.05 * (61.5 - p)))

    def shop(n, piers=()):
        f = Wall("glass").e(0, 60, 3.5, .5, 0, 9, "wood").r(0, 60, 5.5, 5.75, "wood").r(0, 60, 0, .75, "wood").r(0, 60, 7.25, 8.5, "wood").r(0, 60, 8, 8.25, "wood", T)
        for u in piers:
            f.r(u, u + 2, 0, 8.5, "alt").r(u, u + .25, 0, 8.5, "alt", "other")
        return f
    c.b(42, 60, 4, 60, 0, 8.5, shop(18, (0, 9, 16)), shop(56, (0, 14, 30)), None)
    c.b(4, 60, 42, 60, 0, 8.5, shop(18, (0, 9, 16)), shop(18, (0, 8, 16)), None)
    c.b(22, 54, 23, 54, 0, 12, Wall("glass").e(0, 60, 5, .5, 0, 20, "wood").r(0, 60, 0, .75, "wood").r(0, 60, 6, 6.5, "wood"), Wall("glass").e(0, 60, 5, .5, 0, 20, "wood").r(0, 60, 0, .75, "wood").r(0, 60, 6, 6.5, "wood"), None)
    c.b(4, 22, 4, 26, 0, 8.5, shop(18, (0, 8, 16)), shop(22, (0, 9.5, 20)), None)

    def cover(p, q):
        out = np.full(p.shape, -1)
        z = height(p, q)
        front = np.isclose(z, 8.5 + .36 * (q - 3))
        right = np.isclose(z, 8.5 + .62 * (p - 3)) & ~front
        back = np.isclose(z, 8.5 + .47 * (61.5 - q)) & ~front & ~right
        there = ((p > 41) | (p < 23)) & (q < 17) | (q >= 17) & (p > 14.5) | (p <= 14.5) & ((q < 27) | (q > 41))
        side = ~front & ~right & ~back
        # Panes in a loose chequer: darker towards the left, as at 1x.
        u, v = np.where(right, q, p), np.where(right, p, q)
        i, j = np.floor(u / 6.25).astype(int), np.floor((v - 3) / np.where(right, 3.75, 5.5)).astype(int)
        odd = (i + j) % 2 == 0
        glass = np.where(odd, np.where(p > 40, L, R), np.where(p > 28, R, T))
        glass = np.where(right, np.where(odd & (p + q > 60), R, T), glass)
        glass = np.where(back, T, glass)
        g, w = np.array(MATS["glass"]), np.array(MATS["wood"])
        out = g[glass]
        bars = (u % 6.25 < .4) | ((v - 3) % np.where(right, 3.75, 5.5) < .4)
        bars = np.where(back, (p % 3 < .5) | (q % 2.4 < .7), bars)
        out[bars] = w[T]
        fine = front & ((p % 6.25 > 3.1) & (p % 6.25 < 3.35)) | right & ((q % 6.25 > 3.1) & (q % 6.25 < 3.35))
        out[fine & ~bars] = w[R]
        for a in (17, 27.8):  # the two girders
            on = front & (np.abs(q - a) < .9)
            out[on] = np.where(np.abs(q[on] - a) < .3, w[R], w[L])
            on = right & (np.abs(p - (3 + (a - 3) * .36 / .62)) < .7)
            out[on] = np.where(p[on] < 3 + (a - 3) * .36 / .62, w[T], w[R])
        for a in (34.5, 30):  # rails of the window cleaners
            on = front & (np.abs(p - a) < .55) & (q > 17)
            out[on] = np.where(p[on] > a, MATS["roof"][T], MATS["roof"][L])
        second = np.sort(np.stack([8.5 + .36 * (q - 3), 8.5 + .62 * (p - 3), 8.5 + .47 * (61.5 - q), 8.5 + 1.05 * (61.5 - p)]), 0)
        # The ridges: a beam as wide as one pixel at 1x, also along the outer edges on the left, where the roof ends in the sky.
        gap = second[1] - second[0]
        hip = (gap < .62) & ~side
        out[hip] = MATS["roof"][T]
        out[hip & (gap < .22)] = MATS["roof"][L]
        edge = front & (q < 3.6) | right & (p < 3.6) | front & (q < 17.5) & (q >= 17) & (p > 23) & (p < 41)
        out[edge] = w[R]
        out[side] = MATS["roof"][T]
        near = 8.5 + 1.05 * (61.5 - p) - z  # the far left slope is seen edge on, so its ridge needs more width on this side
        out[(near < 1.7) & ~side] = MATS["roof"][T]
        out[(near < 1.7) & (near > 1.2) & ~side] = MATS["roof"][L]
        out[~there] = -1
        return out
    c.surface(3, 61.5, 3, 61.5, height, cover, fine=.1)
    # Glass gables under the cut edges of the roof.
    def gable(top):
        def f(u, z, tone):
            out = Wall("glass").e(0, 60, 3.5, .5, 0, 30, "wood").r(0, 60, 5.5, 5.75, "wood")(u, z, tone)
            out[z / 4 > top(u / 4) - .4] = MATS["wood"][R]
            out[z / 4 > top(u / 4)] = -1
            return out
        return f
    c.wall(*c.at(22 * 4, 42 * 4), *c.at(4 * 4, 42 * 4), 32, 80, gable(lambda u: height(u + 4, 42.)), L, "back")
    c.wall(*c.at(42 * 4, 4 * 4), *c.at(42 * 4, 23 * 4), 32, 80, gable(lambda u: height(42., u + 4)), R)
    # Planted yards.
    beds = c.code == 0
    p, q = c.ground()
    rng = np.random.default_rng(1554)
    for p0, p1, q0, q1 in ((25.5, 34.5, 2.5, 22), (4.5, 22, 29.5, 40)):
        inside = beds & (p > p0 + .5) & (p < p1) & (q > q0 + .5) & (q < q1)
        for v in ((p1 - .75, p1, q0, q1), (p0, p1, q1 - .75, q1), (p0, p1, q0, q0 + .75), (p0, p0 + .75, q0, q1)):
            c.b(*v, 0, 1.75, "alt", "same", Wall("wood", T))
        n = rng.integers(0, 6, c.px.shape)
        clump = np.kron(rng.integers(0, 5, (c.h // 3 + 1, c.w // 3 + 1)), np.ones((3, 3), int))[:c.h, :c.w]
        greens = np.array([(36, 66, 14), (45, 82, 19), (52, 90, 26), (62, 104, 32), (45, 82, 19)])[np.where(n > 1, clump, n)]
        inside &= c.code == 0
        c.over[inside] = np.dstack([greens, np.full(inside.shape, 255)])[inside]
        # Red flowers where the 1x has them: a blossom and a smaller one beside it.
        for x, y in FLOWERS:
            for dx, dy, size in ((0, 0, 3), (4, 2, 2)):
                spot = (c.px >= x * 4 + dx) & (c.px < x * 4 + dx + size) & (c.py >= y * 4 + dy) & (c.py < y * 4 + dy + size)
                c.over[spot & inside] = (212, 0, 0, 255)
                c.over[spot & inside & ((c.px > x * 4 + dx) & (c.py < y * 4 + dy + size - 1))] = (252, 0, 0, 255)
    return c


# Those of the left bed are moved a little: our front wing hides more of it.
FLOWERS = [(81, 58), (83, 58), (88, 59), (90, 60), (85, 61), (88, 61), (94, 61), (86, 62), (95, 62), (92, 63), (89, 64), (89, 66),
           (43, 63), (39, 65), (42, 66), (35, 67), (38, 68), (41, 69)]


def floodlight(c, p, q, z0, z1, lamps):
    """Two poles with a ladder between them, a frame with three lamps on top."""
    for k in (0, 4):
        c.b(p + k, p + k + 1, q, q + .75, z0, z1, "wood", "same", None)
    for z in np.arange(z0 + 1.5, z1 - 1, 2):
        c.beam((p + 4, q, z), (p + 1, q, z), "wood", (T, R))
    # The frame leans over the stand.
    corners = [(p + 7.5, q, z1 + 5.5), (p - 2.5, q, z1 + 5.5), (p - 2.5, q + 1.5, z1 + 1), (p + 7.5, q + 1.5, z1 + 1)]
    for a, b in zip(corners, corners[1:] + corners[:1]):
        if a[0] != b[0]:
            c.beam(a, b, "wood", (T, R, L))
        else:
            c.wire([a, b], "wood", R, 2)
    for k in range(3):
        x, y = c.at((p + 5 - 3.5 * k) * 4, (q + .75) * 4)
        y -= (z1 + 3.25) * 4
        box = (np.abs(c.px + .5 - x) < 5.5) & (np.abs(c.py + .5 - y - (c.px - x) * .15) < 4)
        inner = (np.abs(c.px + .5 - x) < 4.5) & (np.abs(c.py + .5 - y - (c.px - x) * .15) < 3)
        c.dye(box, (96, 96, 100))
        if lamps:
            c.dye(inner, (252, 212, 0))
            c.dye(inner & (c.py < y) & (c.px > x - 3), (255, 248, 128))
        else:
            c.dye(inner, (184, 184, 184))
            c.dye(inner & (c.py < y - 1), (216, 216, 216))


def goal(c, x0, y0, x1, y1, high, bar, front=True):
    """Two white posts and a bar, on the picture."""
    white, grey = (200, 200, 200), (148, 148, 148)
    n = int((x1 - x0) * 4)
    for k in range(n + 2):
        y = int((y0 + (y1 - y0) * k / n - bar) * 4)
        c.over[y:y + 2, int(x0 * 4) + k] = (*white, 255)
        c.over[y + 2, int(x0 * 4) + k] = (*grey, 255)
    for x, y in ((x0, y0), (x1, y1)):
        a = int(x * 4)
        c.over[int((y - high) * 4):int(y * 4), a:a + 2] = (*white, 255)
        c.over[int((y - high) * 4):int(y * 4), a] = (*grey, 255)


def rugby_ground(stage):
    """Two stands with two tiers each, floodlights and a score board."""
    c = House(stage, 64, 88, 88.75, 128)
    if stage:
        return c
    rng = np.random.default_rng(1479)
    seats = np.zeros(c.px.shape, bool)

    def tier(p0, p1, qa, za, qb, zb):
        """Seats between two lines along p."""
        nonlocal seats
        before = c.code.copy(), c.z.copy()
        lo, hi = min(qa, qb), max(qa, qb)
        c.surface(p0, p1, lo, hi, lambda p, q: za + (zb - za) * (q - qa) / (qb - qa), lambda p, q: np.full(p.shape, SEAT))
        new = (c.code != before[0]) | (c.z != before[1])
        seats = seats & ~new | new
    # Far stand, facing us.
    tier(8, 62, 54, 1.5, 62.5, 7)
    lower = seats.copy()
    c.wall(*c.at(62 * 4, 54 * 4), *c.at(8 * 4, 54 * 4), 0, 7, Wall("alt").r(0, 99, 1.5, 1.75, "alt", T), L, "back")
    seats &= c.code == SEAT
    side = lambda u, z, tone: np.where((z / 4 < 1.5 + u / 4 * .6) & (z / 4 > u / 4 * .08) | (u > 26) & (z < 62) | (u / 4 > 2.5) & (z / 4 > 9.5 + (u / 4 - 3.5) * .3) & (z / 4 < 10.5 + (u / 4 - 3.5) * .9), MATS["alt"][R], -1)  # noqa: E731
    c.wall(*c.at(8 * 4, 54 * 4), *c.at(8 * 4, 63.5 * 4), 0, 64, side, R)
    tier(8, 62, 57.5, 10.5, 63, 15.25)
    c.wall(*c.at(62 * 4, 230), *c.at(8 * 4, 230), 36, 43, Wall("alt").r(0, 99, 10.5, 10.75, "alt", T), L, "back")
    c.beam((62, 63.2, 15.75), (8, 63.2, 15.75), "alt", (T, T, L))
    c.beam((62, 54, 2), (8, 54, 2), "alt", (T, T))
    for a, b in (((62, 57.5, 11), (62, 63, 15.5)), ((62, 54, 2), (62, 59, 5.5)), ((8, 57.5, 11), (8, 63, 15.5)), ((8, 54, 2), (8, 61, 6.5))):
        c.beam(a, b, "alt", (T, T))
    far = c.code == SEAT
    # The score board.
    c.b(29, 44.5, 56.5, 57.5, 4, 10.75, Wall("alt"))
    floodlights = House(0, 64, 88, 88.75, 128)
    floodlight(floodlights, 47, 64, 8, 21, True)
    floodlight(floodlights, 19, 64, 8, 21, True)
    behind = c.code == 0
    c.code[behind], c.over[behind] = floodlights.code[behind], floodlights.over[behind]
    aisles = (np.floor(c.ground()[0] * 2) % 18 == 0)
    crowd(c, far & ~aisles, rng)
    paste(c, 77, 26, small_overlay("2x2_mallandstadia_overlaynormal.png", 130 + 77, 1 + 26, 14, 14))
    # What the overlay of 1x shows beside the board belongs to the crowd.
    board = np.zeros(c.px.shape, bool)
    board[26 * 4:40 * 4, 77 * 4:91 * 4] = True
    wrong = board & (c.code != MATS["alt"][L])
    c.over[wrong & (c.code != SEAT)] = 0
    c.over[wrong & (c.code == SEAT)] = 0
    crowd(c, wrong & far & ~aisles, rng)
    # Near stand, seen from behind.
    c.layer()
    seats[:] = False
    c.code[c.code == SEAT] = MATS["alt"][L]
    tier(9, 59.5, 1, 14.5, 11, 9.5)
    tier(9, 59.5, 1, 6.5, 11, 1.5)
    near = c.code == SEAT

    def end(u, z, tone):
        u, z = u / 4, z / 4
        upper = (z < 15 - u * .5) & (z > 14 - (11 - u) * .8 - 2.2 + (u - 5) * .3)
        lower = (z < 7 - u * .5) & (z > -1)
        return np.where((u < 3.5) & (z < 14) & (z > 0) | upper | lower & (z > u * .05), MATS["alt"][R], -1)
    c.wall(*c.at(9 * 4, 0), *c.at(9 * 4, 11 * 4), 0, 60, end, R)
    rear = Wall("alt")
    for u in range(0, 51, 4):
        rear.r(u + 2.75, u + 3.5, 0, 14.25, "alt", R).r(u + 3.5, u + 3.75, 0, 14.25, "alt", L)
        rear.r(u, u + 1.75, 7, 9.5, None).r(u, u + 1.75, 7, 7.5, "alt", T)
        rear.r(u, u + 1.75, 1, 3.5, "wood", L).r(u + .25, u + 1.5, 1, 3.25, "wood")
    c.wall(*c.at(59.5 * 4, 0), *c.at(9 * 4, 0), 0, 60, rear.r(0, 99, 14, 14.75, "alt").r(0, 99, 14.5, 15, "alt", T), L, "back")
    windows = c.code == 0
    c.beam((59.5, 11, 10), (9, 11, 10), "alt", (T, T, L))
    crowd(c, near & (c.code == SEAT), rng)
    p, q = c.ground()
    openings = windows & (c.px > 18) & (c.px < 224) & (c.py > 170) & (q > -1) & (q + p > 9) & (q < 12)
    crowd(c, openings & (c.py + .5 > 236 + (c.px - 16) * .5 - 44) & (c.py < 236 + (c.px - 16) * .5 - 22), rng)
    for p0 in (44, 16):
        front = House(0, 64, 88, 88.75, 128)
        floodlight(front, p0, -1.25, 0, 22, False)
        on = (front.code != 0) | (front.over[..., 3] > 0)
        c.code[on], c.over[on] = front.code[on], front.over[on]
    goal(c, 35, 42, 41, 39, 11, 4)
    goal(c, 90, 72, 96, 69, 11, 4)
    # Seats without a painted person stay brown steps.
    c.code[c.code == SEAT] = MATS["alt"][L]
    return c


def football_ground(stage):
    """A covered stand all round, open at two gates."""
    c = House(stage, 64, 88, 88.75, 128)
    if stage:
        return c
    rng = np.random.default_rng(1483)
    p0, p1, q0, q1 = .5, 64, 3.5, 62.5
    deep, eave, ridge = 6, 8.25, 10

    def seats(a0, a1, b0, b1, along):
        def h(p, q):
            t = (p - 60.5) if along == "q" else (q - 56)
            return np.clip(t, 0, 9) * .7 + .75
        c.surface(a0, a1, b0, b1, h, lambda p, q: np.full(p.shape, SEAT))
    # Far side: seats, a low front wall, posts, the roof.
    seats(58, 64, 10, 57, "q")
    seats(37, 59, 56, 62.5, "p")
    seats(.5, 27, 56, 62.5, "p")
    c.wall(*c.at(58 * 4, 10 * 4), *c.at(58 * 4, 57 * 4), 0, 3, Wall("alt").r(0, 99, 2.75, 3, "alt", T), R)
    for a, b in ((37, 59), (.5, 27)):
        c.wall(*c.at(b * 4, 56 * 4), *c.at(a * 4, 56 * 4), 0, 3, Wall("alt").r(0, 99, 2.75, 3, "alt", T), L, "back")
    c.code[(c.code == SEAT) & (np.floor((c.ground()[0] - c.ground()[1]) * 2) % 26 == 0)] = MATS["alt"][L]
    crowd(c, (c.code == SEAT) & (c.px < 246), rng, -.5)
    crowd(c, c.code == SEAT, rng, .5)
    c.b(58, 63, 55, 61, 0, 8, "alt")
    for q in (56, 33, 21):
        c.b(57.5, 58, q, q + .75, 0, eave, "wood")
    for p in (57, 36.5, 27, 7):
        c.b(p, p + .75, 55.5, 56, 0, eave, "wood")

    def roof(a0, a1, b0, b1, outer, inner, along, tone, fasc):
        """One sloping plane: from the outer line (high) to the inner one."""
        def h(p, q):
            t = ((q if along == "p" else p) - inner) / (outer - inner)
            return eave + (ridge - eave) * t

        def look(p, q):
            t = ((q if along == "p" else p) - inner) / (outer - inner)
            v = p if along == "p" else q
            out = np.full(p.shape, MATS["roof"][tone])
            out[v % 3 < .3] = MATS["roof"][T if tone == R else R]
            out[t < .07] = MATS["wood"][fasc]
            out[t > .95] = MATS["roof"][T]
            m = np.minimum(p1 - p, q1 - q) if outer > 30 else np.minimum(p - p0, q - q0)
            mine = (p1 - p if along == "q" else q1 - q) if outer > 30 else (p - p0 if along == "q" else q - q0)
            return np.where(mine <= m + .01, out, -1)
        c.surface(a0, a1, b0, b1, h, look, fine=.1)
    roof(57, 64, 3.5, 62.5, 64, 57.5, "q", R, R)
    roof(37, 64, 55, 62.5, 62.5, 56, "p", L, L)
    roof(.5, 27, 55, 62.5, 62.5, 56, "p", L, L)
    # The ends beside the gates: posts, a sloping beam, seats in profile.
    for p in (37,):
        x, y = c.at(p * 4, 56 * 4)

        def end(u, z, tone):
            u, z = u / 4, z / 4
            out = np.where(z < 1 + u * .7, MATS["alt"][R], -1)
            out[(z > 7 + u * .25) & (z < 8.5 + u * .27)] = MATS["wood"][L]
            out[(u < .75) & (z < 8.5)] = MATS["wood"][R]
            out[(np.abs(z - 1 - u * .7) < .25)] = MATS["alt"][T]
            return out
        c.wall(x, y, x + 26, y - 13, 0, 44, end, R)
    # Video screen.
    c.layer()
    c.wall(28 * 4, 170, 41 * 4, 144, 0, 34, Wall("wood").r(0, 14, 8, 8.5, "wood", T).r(0, .5, 0, 12, "wood", L), R)
    screen = small_overlay("2x2_mallandstadia_overlaynormal.png", 259 + 30, 10 + 22, 10, 11)
    for i in range(11):
        for j in range(10):
            rgb = screen[i][j]
            if rgb is not None:
                a, b = (22 + i + 9) * 4, (30 + j) * 4
                c.over[a:a + 4, b:b + 4] = (*rgb, 255)
    # Near side, seen from outside.
    c.layer()

    def outside(f, doors=False):
        f.r(0, 99, 7.25, 11.5, "main").r(0, 99, 11.25, 11.5, "main", T).r(0, 99, 7, 7.5, "alt", T).e(4, 99, 8, .25, 7.5, 11.25, "main", "other")
        f.e(0, 99, 8, .75, 0, 7, "alt", "other").r(0, 99, 0, .75, "alt", "other")
        if doors:
            for k in range(5):
                u = 21 + 4 * k
                f.r(u, u + 2, 0, 3.75, "wood").r(u + .25, u + .75, .5, 3.5, "glass").r(u + 1.25, u + 1.75, .5, 3.5, "glass").r(u, u + 2, 3.75, 4, "wood", T)
        else:
            f.e(2.5, 99, 8, 3, 3.5, 5, "glass").e(2.5, 99, 8, 3, 3.25, 3.5, "alt", T)
        return f
    left, right = outside(Wall("alt")), outside(Wall("alt"), True)
    gate = left.r(26, 37, 0, 99, None)
    c.wall(*c.at(64 * 4, 14), *c.at(2, 14), 0, 46, gate, L, "back")
    c.wall(*c.at(2, 14), *c.at(2, 250), 0, 46, right, R)
    roof(.5, 6, 3.5, 62.5, .5, 6, "q", L, L)
    roof(.5, 26.5, 3.5, 9, 3.5, 9, "p", R, R)
    roof(37.5, 64, 3.5, 9, 3.5, 9, "p", R, R)
    c.b(-1, .5, 17.5, 49, 4.5, 5.25, "wood")
    # Inside of the gate, in the left wall.
    x, y = c.at(37.5 * 4, 14)

    def gate_end(u, z, tone):
        u, z = u / 4, z / 4
        out = np.where(z < 1.5 + u * .1, MATS["alt"][R], -1)
        out[(u < .75) & (z < 10)] = MATS["alt"][R]
        out[(z > 8) & (z < 10 - u * .1)] = MATS["wood"][R]
        out[(u > 5.25) & (z < 9)] = MATS["wood"][R]
        out[(u > 4.5) & (u <= 5.25) & (z < 8)] = MATS["wood"][L]
        out[(z > 1.5) & (z < 5.5 - u * .7) & (u > .75)] = SEAT
        return out
    c.wall(x, y, x + 24, y - 12, 0, 44, gate_end, R)
    crowd(c, c.code == SEAT, rng, .5)
    goal(c, 43, 47, 49.5, 43.75, 3.5, 3.5)
    c.code[c.code == SEAT] = MATS["alt"][L]
    return c


N_2X2_MALLANDSTADIA = [mall, rugby_ground, football_ground]

from headquarters import HQS  # noqa: E402, F401
