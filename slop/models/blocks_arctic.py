"""Larger town buildings of the arctic climate: office blocks, hotel, shops. Units are pixels of the 1x sprite."""
import numpy as np
from housekit import L, MATS, R, T, House, Painted, Wall, beams


def corner_block(stage):
    """1x2 tiles: brick and stone, blue fins in front of a glass wall, a heavy cornice."""
    c = House(stage, 32, 115, 115.75, 96)
    if stage == 2:
        c.floor(2, 32, 16, 50)
        for x, y in ((18, 42), (30, 36), (42, 30), (54, 24), (45, 56)):
            c.put(x, y + 50, 2, 2, 17, Wall("alt").r(0, 9, 15, 15.5, "alt", T), "same", Wall("alt", T))
        for x, y in ((58, 48), (68, 43), (78, 38)):
            c.put(x, y + 50, 3, 3, 10, Wall("main").r(0, 9, 8, 8.5, "main", T), "same", Wall("main", T))
        return c
    left = Wall("alt").r(0, 99, 0, 1.25, "alt", "other")
    for k in range(7):
        z = 3.75 + 9 * k
        for u in (4, 10, 16, 22):
            left.win(u, u + 4, z, z + 6, 2, 2, border=True, deep=1, wide=.25, sill=.75)
        if k:
            left.band(z - 1.25, .5)
    glass = Wall("glass" if stage == 0 else None)
    if stage == 0:
        for z in np.arange(10, 62, 3.9):
            glass.r(0, 99, z, z + .25, "wood")
        glass.e(6, 60, 4, .25, 0, 62, "wood")
    for z in (17.5, 21.5, 40.5, 44.5):
        glass.r(0, 99, z, z + 1, "metal").r(0, 99, z + .75, z + 1, "metal", T)
    left.r(0, .75, 0, 99, "alt", "other")
    fins = Wall("wood", R).e(0, 60, 8, 5, 0, 60, None)
    c.shell(4, 32, 16, 52, 61, Wall(None), glass, inner=(left, fins), floor=False)
    if stage:
        for z in (52, 34, 16, .1):
            c.floor(5, 31, 17, 51, z)
    c.shell(2, 32, 16, 18, 61, left, Wall("alt").r(0, 9, 0, 1.25, "alt", L), inner=(Wall(None), Wall(None)), floor=False)
    c.b(27, 30.5, 14.75, 16, 23.5, 58, "main", "main", Wall("main", T))
    c.b(1, 4, 20, 51, 3, 7.75, "main", Wall("main").r(0, 99, 3, 3.5, "main", L), Wall("main", T))
    for q in (20, 28, 36, 44):
        c.b(1, 4, q, q + 1, 7.75, 61, Wall("wood").r(2.75, 3, 0, 99, "wood", R), "wood")
    for k in range(3):
        c.b(-.5 + k * .75, 4, 18.5 + k * .5, 43.5 - k * .5, k, k + 1, "roof", "roof", Wall("roof", T))
    cornice = Wall("main").r(0, 99, 61, 61.5, "main", L).r(0, 99, 64, 64.25, "main", T).r(0, 99, 67.5, 68, "main", "other").r(0, 99, 68, 68.25, "main", T)
    for v in ((33, 34, 14, 54), (2, 34, 53, 54), (2, 34, 14, 15), (2, 3, 14, 54)):
        c.b(*v, 61, 70, cornice, "same", Wall("main", T))
    if stage:
        return c
    c.floor(3, 33, 15, 53, 69, "roof")
    ribs = Wall("alt").e(1, 20, 2, .75, 0, 99, "alt", L)
    c.b(7.5, 15.5, 28.5, 40.5, 69, 81, Wall("alt").win(4, 7, 73, 77.5, 2, 2, border=True), ribs, "roof")
    c.rim_(7.5, 15.5, 28.5, 40.5, 80.5, 81.5, .75, "main")
    c.aircon(20, 20, 69, 3)
    c.aircon(24, 40, 69, 2, "q")
    c.b(16, 19, 44, 47, 69, 70, "metal", "same", "glass")
    c.mast(11, 36, 81, 90)
    return c


N_1X2_TALLOFFICEBLOCK = [corner_block]


def alpine_hotel(stage):
    """2x1 tiles: a long ground floor with a terrace on top and two broad gables."""
    c = House(stage, 64, 75, 75.75, 96)
    if stage == 2:
        c.floor(44, 64, 6, 32).floor(20, 44, 10, 32).floor(20, 40, 6, 32).floor(6.5, 20, 13.5, 32)
        for x, y in ((8, 41), (31, 29), (26, 50), (32, 53), (50, 62), (51, 39), (59, 59), (71, 49), (71, 65), (87, 57)):
            c.put(x, y, 1, 1, 6, "alt")
        return c
    nothing = Wall(None), Wall(None)

    def row(us, z=1.5):
        f = Wall("alt").r(0, 99, 0, .75, "alt", "other")
        for u in us:
            f.win(u, u + 3, z, z + 3.75, 2, 2, border=True, deep=.75, wide=.25)
        return f

    def deck(p0, p1, q0, q1, over=.5):
        c.floor(p0 - over, p1 + over, q0 - over, q1 + over, 6, "roof")
        c.b(p0 - over, p1 + over, q0 - over, q0 - over + .25, 5.25, 6, "roof", None, None)
        c.b(p0 - over, p0 - over + .25, q0 - over, q1 + over, 5.25, 6, None, "roof", None)
    c.shell(44, 64, 6, 14, 6, row((2, 6, 12, 16)), row(()), inner=nothing)
    c.shell(20, 44, 10, 14, 6, row(()), row(()), inner=nothing)
    c.shell(20, 40, 6, 14, 6, row((4, 8.5, 14.5)), row(()), inner=nothing)
    c.shell(6.5, 20.5, 13.5, 32, 6, row((2.5, 6.75, 10.5)), row((3, 8.5, 14.5)), inner=nothing)
    if stage:
        c.shell(9.5, 20.5, 13.5, 18.5, 12, row((2.5, 6.75), 7.75), Wall(None), inner=nothing, floor=False, z0=6)
        c.floor(20, 64, 14, 32)
    deck(44, 64, 6, 14)
    deck(20, 44, 10, 14)
    deck(20, 40, 6, 14)
    for a in (46.5, 20.5):
        gable = Wall("alt").r(0, 99, 6, 6.5, "alt", "other")
        for u in (2, 9, 13):
            gable.win(u, u + 3, 7.75, 11.25, 2, 2, border=True, deep=.75, wide=.25)
        gable.win(7, 9, 12.5, 14.25, 2, 1, border=True, deep=0, sill=.25)
        c.shell(a, a + 17.5, 10, 32 if stage == 0 else 14, 11, gable, row((1.25,), 7.75), gl=4.75, inner=nothing, floor=False, z0=6)
    hall = Wall("alt").win(3, 6, 7.75, 11.25, 2, 2, border=True, wide=.25)
    c.shell(38, 46.5, 13.5, 20, 13 if stage == 0 else 11, hall, Wall("alt"), inner=nothing, floor=False, z0=6)
    if stage:
        for p, q in ((60, 31), (40, 31), (20, 31), (7, 31)):
            c.b(p, p + 1, q, q + 1, 0, 6, "alt")
        return c

    def cut(p, q):
        return (q < 18) | (q > 26) | (p < 24) | (p > 58)
    for a, line in ((46.5, 4.75), (20.5, [(0, 1.75), (5.25, 4.75), (14, 0)])):
        c.pitched(a - .5, a + 18, 9.25, 32.5, 10.75, 5, "q", trim="roof", where=cut)
        # The wall of the rear half, seen over the flat roof between.
        c.shell(max(a, 24), a + 17.5, 26, 32, 11, Wall("alt"), Wall(None), gl=line, z0=14, floor=False)
    c.b(58, 58.5, 18, 26, 13.5, 15, None, "alt", None)
    c.b(24, 58, 18, 18.25, 11.5, 14, Wall("roof").r(0, 99, 13.25, 13.5, "roof", R), None, None)
    c.floor(24, 58, 18, 26, 14, "roof").floor(38.5, 46.25, 13.25, 18, 14, "roof")
    c.b(38.5, 46.25, 13.25, 13.5, 13.25, 14, "roof", None, None)
    for p in range(27, 58, 5):
        c.wire([(p, 18, 14), (p, 26, 14)], "roof", R)
    for p in (48, 33):
        c.b(p, p + 3, 20, 23, 14, 15.25, "metal", "same", "glass")
    # Two rooms on top of the lower wing.
    c.b(9.5, 20.5, 13.5, 18.5, 6, 12, row((2.5, 6.75), 7.75), Wall("alt").win(1, 3.5, 7.75, 11.25, 2, 2, border=True, wide=.25), None)
    c.floor(6, 9.5, 13, 32.5, 6, "roof").floor(9.5, 21, 18.5, 26, 6, "roof")
    c.b(6, 6.25, 13, 32.5, 5.25, 6, None, "roof", None)
    c.b(6, 9.5, 13, 13.25, 5.25, 6, "roof", None, None)
    c.b(9.75, 20.5, 26, 32, 6, 12, row((1.5, 5.75), 7.75), row((1.5,), 7.75), None)
    for v in ((9, 21, 13, 19), (9.25, 21, 25.5, 32.5)):
        c.floor(*v, 12.25, "roof")
        c.b(v[0], v[1], v[2], v[2] + .25, 11.5, 12.25, "roof", None, None)
        c.b(v[0], v[0] + .25, v[2], v[3], 11.5, 12.25, None, "roof", None)
    c.b(44, 44.5, 10.25, 10.75, 0, 13, "metal")
    return c.plug()


N_2X1_HOTEL = [alpine_hotel]


def lattice(n, step, first, top, base=0, pitch=4, pier=("alt", 1), sill="wood", spandrel="metal"):
    """Windows between upright piers. One storey: spandrel, sill line, pane with one bar."""
    f = Wall("glass").r(0, 99, 0, 99, "glass")
    f.glazing = [0, 1]
    wide = pier[1]
    for z in np.arange(base, top - 1, pitch):
        f.r(0, 99, z, z + 1.25, spandrel).r(0, 99, z + 1, z + 1.25, spandrel, T).r(0, 99, z + 1.25, z + 1.75, sill, T).r(0, 99, z + pitch - .25, z + pitch, sill)
        for u in np.arange(first, n, step):
            m = u + wide + (step - wide) / 2
            f.r(m, m + .25, z + 1.75, z + pitch, sill)
    for u in np.arange(first, n, step):
        f.r(u, u + wide, 0, top, pier[0]).r(u + wide, u + wide + .5, 0, top, pier[0], "other").r(u, u + .25, 0, top, pier[0], T)
    return f


def core(c, p, q, w=6, z=20):
    """The lift shaft that rises first."""
    c.rim_(p, p + w, q, q + w, 0, z, 1.5, "main")
    c.floor(p + 1.5, p + w - 1.5, q + 1.5, q + w - 1.5, z - 4)
    return c


def glass_slab(stage):
    """A curtain wall with an annexe on thin legs."""
    c = House(stage, 40, 119, 123)
    if stage == 2:
        c.floor(0, 30, 0, 20)
        core(c, 19, 9)
        for q in (0, 5, 10, 19):
            c.b(0, 1, q, q + 1, 0, 15, "alt")
        return c

    def curtain(n, step, top, base=0):
        f = Wall("glass").r(0, 99, 0, 99, "glass")
        f.glazing = [0, 1]
        for z in np.arange(base + 1.5, top - 3, 7):
            f.r(0, 99, z, z + 1, "alt").r(0, 99, z + .75, z + 1, "alt", T).r(0, 99, z + 4, z + 4.25, "alt")
        f.e(step / 2, n, step, .25, base, top, "alt").e(0, n, step, 1, base, top, "alt").r(n - 1, n, 0, top, "alt")
        return f.r(0, 99, top - 3.5, top, "alt").r(0, 99, top - 3.75, top - 3.5, "alt", L)
    if stage:
        for k in range(5):
            c.floor(.5, 29.5, .5, 19.5, 9.5 + 14 * k * .98, "metal", L)
        c.floor(.5, 29.5, .5, 19.5, 66, "metal", L).floor(0, 30, 0, 20)
    frame = Wall(None).e(0, 30, 6, .75, 0, 66, "alt"), Wall(None).e(0, 20, 5, .75, 0, 66, "alt")
    c.body(0, 30, 0, 20, 0, 67, curtain(30, 6, 67), curtain(20, 5, 67), rim=.75, floor=False, inner=frame)
    if stage:
        return c
    for p, q, w, h in ((20, 6, 8, 3.5), (5, 11, 7, 5)):
        c.b(p, p + w, q, q + 7, 66, 66 + h, Wall("alt").r(1, 3, 0, 65 + h, "wood", L).r(4, 6, 63.75 + h, 64.75 + h, "metal"), "alt", "roof")
        c.rim_(p, p + w, q, q + 7, 65.5 + h, 66.25 + h, .75)
    c.mast(8, 15, 71, 85, "alt")
    c.aircon(14, 14, 66, 3)
    c.aircon(2, 3, 66, 1)
    c.b(0, 30, -5.5, 0, 7, 21.5, curtain(30, 6, 21.5, 7), curtain(5.5, 4.5, 21.5, 7), "roof")
    c.rim_(0, 30, -5.5, 0, 21, 22, .75)
    c.b(0, 30, -5.5, 0, 6.5, 7, "alt", "alt", None)
    for p in (0, 6, 12, 18, 25, 29.25):
        c.b(p, p + .75, -5.5, -4.75, 0, 7, "alt", "same", None)
    return c


def twin_shafts(stage):
    """A tower of narrow bays with two lower shafts in front."""
    c = House(stage, 27, 118.5, 123)
    if stage == 2:
        c.floor(0, 24, 0, 23).floor(-5.5, 0, .5, 6).floor(-5.5, 0, 16, 22)
        return core(c, 13.5, 9.5)
    top = 72
    left, right = lattice(24, 4, .5, 69), lattice(23, 4, .5, 69)
    for f in (left, right):
        f.r(0, 99, 68.5, top, "main").r(0, 99, 71.5, top, "main", T).r(0, 99, 68.5, 68.75, "main", L)
    if stage:
        for z in range(65, 0, -12):
            c.floor(.5, 23.5, .5, 22.5, z, "metal", L)
        c.floor(0, 24, 0, 23).floor(-5.5, 0, .5, 6).floor(-5.5, 0, 16, 22)
    c.body(0, 24, 0, 23, 0, top, left, right, rim=1, mat="main", floor=False)
    if stage:
        return c
    c.b(12, 19, 11, 16, 71, 75, Wall("alt").r(1, 2.5, 0, 74.5, "wood"), Wall("alt").r(1, 4, 72.5, 73.75, "metal", L), "roof")
    c.mast(14, 13, 75, 82)
    c.aircon(5, 5, 71, 3)
    c.aircon(6, 12, 71, 2, "q")
    for q in (.5, 16):
        shaft = lattice(6, 4, .75, 42)
        c.b(-5.5, 0, q, q + 5.5, 0, 42, shaft, shaft, None)
        c.b(-6, .25, q - .5, q + 6, 42, 45, Wall("main").r(0, 9, 42, 42.25, "main", L).r(0, 9, 44.75, 45, "main", T), "same", "roof")
        c.rim_(-6, .25, q - .5, q + 6, 44.5, 45.25, .75, "main")
    return c


def mansards(stage):
    """Two storeys of set-back roofs, a blue band under the attic."""
    c = House(stage, 26, 120, 123)
    if stage == 2:
        c.floor(0, 25, 0, 31)
        for p, q in ((0, 0), (23, 0), (0, 29), (23, 29)):
            c.b(p, p + 2, q, q + 2, 0, 9, Wall("alt").r(0, 9, 7.75, 8.25, "alt", T), "same", Wall("alt", T))
        return c

    def front(n, top, band=None):
        f = lattice(n, 4, .5, top, spandrel="alt", pier=("alt", 1.25))
        if band:
            f.glass(0, n, band + 7, top, 1, 1, None).e(.5, n, 4, 1.25, band + 7, top, "alt").e(1.75, n, 4, .5, band + 7, top, "alt", "other").r(0, 99, band + 10.5, band + 10.75, "wood")
            f.r(0, 99, band, band + 7, "wood").r(0, 99, band + 6.5, band + 7, "wood", T).r(0, 99, band, band + .5, "wood", L).r(0, 99, band + 3.25, band + 3.5, "wood", "other")
        return f.r(0, .5, 0, top, "wood").r(0, 99, top - 1, top, "metal").r(0, 99, top - .25, top, "metal", T)
    if stage:
        for z in (58, 46, 34, 22, 10):
            c.floor(.5, 24.5, .5, 30.5, z, "metal", L)
        c.floor(0, 25, 0, 31)
        c.body(0, 25, 0, 31, 0, 63, front(25, 63, 49), front(31, 63, 49), rim=.5, mat="metal", floor=False)
        return c
    c.b(0, 25, 0, 31, 0, 63, front(25, 63, 49), front(31, 63, 49), None)

    def slope(z, rise, run, p1, q1, p0=0., q0=0.):
        return lambda p, q: z + rise * np.minimum(1, np.minimum(np.minimum(p - p0, q - q0), np.minimum(p1 - p, q1 - q)) / run)
    c.relief(0, 25, 0, 31, slope(63, 8.5, 4.5, 25, 31))
    c.b(4.5, 20.5, 4.5, 28.5, 71, 89.5, front(16, 89.5), front(24, 89.5), None)
    c.relief(4.5, 20.5, 4.5, 28.5, slope(89.5, 5.5, 3, 20.5, 28.5, 4.5, 4.5))
    c.rim_(7.5, 17.5, 7.5, 25.5, 94.75, 95.5, .5, "alt")
    c.b(11, 15, 14, 19, 95, 98, Wall("alt").r(1, 2.5, 0, 97.5, "wood"), Wall("alt").r(1, 4, 96, 97, "metal", L), "roof")
    c.aircon(10, 9.5, 95, 2)
    c.mast(13, 17, 98, 106)
    return c


def on_columns(stage):
    """A glass block above an open plinth of brick columns."""
    c = House(stage, 30, 120, 123)

    def column(p, q, w=3, z=10):
        c.b(p, p + w, q, q + w, 0, z, Wall("main").r(0, 9, 0, .75, "main", "other").r(0, 9, z - 1.5, z - 1.25, "main", T), "same", Wall("main", T))
    if stage == 2:
        c.floor(4, 21, 4, 21)
        for p, q in ((21, 21), (21, 0), (15.5, 0), (0, 0)):
            column(p, q)
        for p, q in ((5, 0), (0, 5), (0, 13), (0, 21), (13, 21)):
            c.floor(p, p + 3, q, q + 3)
        return c
    for p, q in ((21, 21), (21, 13), (13, 21), (21, 5), (5, 21)):
        column(p, q)
    c.b(6, 18, 6, 18, 0, 10, Wall("alt").r(2, 6, 0, 8, "wood", L), Wall("alt").glass(2, 9, 0, 8, 4, 2), None)
    for p, q in ((21, 0), (13, 0), (5, 0), (0, 21), (0, 13), (0, 5), (0, 0)):
        column(p, q)
    slab = Wall("main").r(0, 99, 10, 10.25, "main", L).r(0, 99, 12.75, 13, "main", T)
    c.b(-.5, 24.5, -.5, 24.5, 10, 12, slab, slab, Wall("metal", L))
    c.rim_(-.5, 24.5, -.5, 24.5, 11.5, 13.5, 1, "main")
    if stage:
        c.floor(1, 23, 1, 23, 16, "metal", L)
        c.rim_(-.25, 24.25, -.25, 24.25, 16.5, 20, 1, "main")
        return c
    for a in (2, 6.5, 13, 18, 22.5):  # posts that stand outside the slab
        c.b(a, a + 1, -1.25, -.5, 6.5, 16, "alt")
        c.b(-1.25, -.5, a, a + 1, 6.5, 16, "alt")

    def curtain(piers):
        f = Wall("wood")
        for z in np.arange(18, 66, 4):
            f.r(0, 99, z, z + 1, "metal").r(0, 99, z + .75, z + 1, "metal", T).r(0, 99, z + 1, z + 1.5, "wood", T).r(0, 99, z + 2, z + 4, "glass").r(0, 99, z + 3.75, z + 4, "wood", L)
        f.e(2, 26, 2, .25, 17, 66, "wood").r(0, 99, 17, 20, "main").r(0, 99, 19.75, 20, "main", T)
        for u in piers:
            f.r(u, u + 1, 0, 67, "alt").r(u + 1, u + 1.75, 0, 67, "alt", "other").r(u, u + .25, 0, 67, "alt", T)
        return f.r(0, 99, 65.75, 67, "metal").r(0, 99, 67, 70, "wood").r(0, 99, 69.5, 70, "wood", T).r(0, 99, 67, 67.25, "wood", L)
    c.b(0, 24, 0, 24.5, 17, 70, curtain((1, 9, 13, 21)), curtain((1, 9, 15, 23)), None)
    c.floor(0, 24, 0, 24.5, 69, "roof")
    c.rim_(0, 24, 0, 24.5, 68.75, 70, .75, "wood")
    c.b(9, 16, 10, 16, 69, 73, Wall("alt").r(1, 2.5, 0, 72.5, "wood").r(4, 6, 70.5, 71.75, "metal"), "alt", "roof")
    c.mast(12, 13, 73, 81)
    c.aircon(3, 4, 69, 3)
    c.aircon(4, 17, 69, 2)
    return c


TALLOFFICEBLOCK = [glass_slab, twin_shafts, mansards, on_columns]


def stone_block(stage):
    """A wide block that sticks out over brick piers, with a round stair tower."""
    c = House(stage, 31.5, 94, 97)

    def pier(p0, p1, q0, q1, z=13):
        c.b(p0, p1, q0, q1, 0, z, Wall("main").r(0, 9, 0, 1, "main", "other").r(0, 9, 1, 1.25, "main", T).r(0, 9, z - 1.5, z - 1.25, "main", "other"), "same", Wall("main", T))
    if stage == 2:
        c.floor(5, 22, 5, 22)
        for a in (0, 22.5):
            for b in (0, 22.5):
                pier(a, a + 4, b, b + 4, 12)
        for a in (6, 17):
            for v in ((a, a + 4, 0, 4), (a, a + 4, 22.5, 26.5), (0, 4, a, a + 4), (22.5, 26.5, a, a + 4)):
                pier(*v, 11)
        return c
    shop = Wall("glass" if not stage else None).e(0, 30, 2, .5, 0, 13, "alt").r(0, 99, 8.5, 9, "alt").r(0, 99, 0, .75, "alt")
    c.b(2, 25, 2, 25, 0, 13, shop, shop, None)
    if stage:
        c.floor(2, 25, 2, 25)
    for a, b in ((22, 26.5), (16, 20), (6.5, 12.5), (0, 4.5)):
        pier(a, b, 0, 2)
        pier(0, 2, a, b)
    pier(0, 4, 0, 4)

    def front(skip=()):
        f = Wall("alt")
        for k in range(8):
            u = 4 * k
            if k < 7 and k not in skip:
                for z in range(14, 45, 6):
                    f.glass(u + 1.75, u + 4, z, z + 4.25, 1, 1, "main").r(u + 1.75, u + 4, z + 1.5, z + 2.5, "main").r(u + 1.75, u + 4, z + 2.25, z + 2.5, "main", T)
                    f.r(u + 1.5, u + 4, z - .25, z, "alt", T).r(u + 1.5, u + 1.75, z, z + 4.25, "alt", "other")
            f.r(u + .5, u + 1.5, 13, 46, "alt", "other").r(u + .5, u + .75, 13, 46, "alt", T)
        return f.r(0, 99, 13, 13.5, "alt", L)
    left, right = front((3,)), front()
    if stage:
        c.floor(-1, 28, -1, 28, 13)
        c.floor(4, 26, 4, 26, 39, "roof")
    c.body(-2, 29, -2, 29, 13, 50, left, right, rim=0, roof=None, floor=False)
    cornice = Wall("main").r(0, 99, 46, 46.25, "main", L).r(0, 99, 48.5, 48.75, "main", T)
    for v in ((28, 29.5, -2.5, 29.5), (-2.5, 29.5, 28, 29.5), (-2.5, 29.5, -2.5, -1), (-2.5, -1, -2.5, 29.5)):
        c.b(*v, 46, 50, cornice, "same", Wall("main", T))
    # Stair tower, half round.
    x, y = c.at(56, -10)
    c.tube(x / 4, y / 4 + .5, 2.6, 11, 49, Wall("alt").r(-99, 99, 11, 11.5, "alt", L), "roof", (-.75, .8))
    c.tube(x / 4, y / 4 + .5, 3, 49, 53, Wall("main").r(-99, 99, 52.75, 53, "main", T), Wall("alt", T), (-.75, .8))
    if stage:
        return c
    c.floor(-1, 28, -1, 28, 49, "roof")
    c.b(18, 26, 8, 16, 49, 56, Wall("alt").r(1, 4, 52, 54, "metal", L), Wall("alt").r(4, 6.5, 0, 54.5, "wood", L).r(4.25, 6.25, 0, 54.25, "wood"), "roof")
    c.rim_(18, 26, 8, 16, 55.5, 56.5, 1)
    c.aircon(5, 6, 49, 3)
    c.aircon(5, 14, 49, 2, "q")
    c.b(12, 15, 19, 22, 49, 50, "metal", "same", "glass")
    c.mast(22, 12, 56, 64)
    return c


LARGEOFFICEBLOCK = [stone_block]

FONT = {"S": "111100111001111", "H": "101101111101101", "O": "111101101101111", "P": "111101111100100"}


def corner_shop(stage):
    """A block with a cut corner, small gables all round and signs over the windows; only its finished state is used."""
    if stage:
        return None
    c = House(stage, 32, 93, 95)
    red, white = (204, 8, 8), (236, 236, 236)

    def front():
        f = Wall("alt").r(0, 99, 0, .75, "alt", "other")
        for z in (12.5, 27):
            for u in range(5, 28, 4):
                f.win(u, u + 2.25, z, z + 7, 1, 3, border=True, deep=.75, sill=.25).r(u, u + 2.25, z + 7, z + 7.5, "alt", T)
        for u in (5.5, 13.5, 21.5):
            f.win(u, u + 3.5, 2.5, 7.5, 2, 2, border=True, deep=.75, wide=.25)
        for z in (9.5, 21.5):
            f.r(0, 99, z, z + 1, "main").r(0, 99, z + .75, z + 1, "main", T).r(0, 99, z + 1, z + 1.75, "alt", "other").r(0, 99, z + 1.75, z + 3, "alt").r(0, 99, z + 2.75, z + 3, "alt", T)
        return f.r(0, 99, 23.25, 24, "main").r(0, 99, 24, 24.25, "main", T).r(0, 99, 24.5, 26.5, "alt").r(0, 99, 26, 26.5, "alt", T)
    gables = [(0, 0), (4, 0), (10, 3.5), (16, 0), (22, 3.5), (28, 0)]
    # Both walls start behind the cut corner.
    c.shell(0, 28, 0, 28, 35, front().r(0, 4, 0, 99, None), front().r(0, 4, 0, 99, None), gl=gables, gr=gables, floor=False)
    # The cut corner looks straight at us.
    f = Wall("alt", R).r(0, 9, 0, .75, "alt", L)
    for z in (13, 27.5):
        f.r(.75, 7, z, z + 7, "alt", L).r(.75, 6.25, z, z + 7, "glass", T).r(3.4, 3.65, z, z + 7, "wood", R).r(.75, 6.25, z + 3.25, z + 4, "wood", T).r(.75, 1, z, z + 7, "wood", R).r(.5, 7, z - .5, z, "alt", T)
    for z in (9.5, 21.5):
        f.r(0, 9, z, z + 1, "main", R).r(0, 9, z + .75, z + 1, "main", T).r(0, 9, z + 1.75, z + 3, "alt", T)
    f.r(0, 9, 23.25, 24, "main", R).r(0, 9, 24, 24.25, "main", T).r(0, 9, 25, 26.5, "alt", T)
    f.r(.75, 7.25, 0, 8, "alt", L).r(1, 7, 0, 7.5, "glass", T)
    for u in (1, 3.75, 6.75):
        f.r(u, u + .25, 0, 7.5, "wood", R)
    f.r(1, 7, 5.5, 5.75, "wood", R).r(3.25, 3.5, 2.5, 4, "metal", T).r(4.5, 4.75, 2.5, 4, "metal", T)

    def peak(u, z, tone):
        out = np.array(f(u, z, tone))
        out[z / 4 > 38.5 - np.abs(u / 4 - 4) * .85] = -1
        return out
    y = 91 * 4
    c.wall(112, y, 144, y, 0, 160, peak, R)
    for k in range(4):
        c.wall(115, y + 4 * k + 4, 141, y + 4 * k + 4, 0, 5, lambda u, z, t: np.where(z > 2, MATS["wood"][T], MATS["wood"][L]), R)

    def height(p, q):
        def teeth(a):
            return np.interp(a, [4, 10, 16, 22, 28], [0, 3.5, 0, 3.5, 0])
        gl = 35 + np.minimum(teeth(p), (8 - q) * .8 + 2)
        gr = 35 + np.minimum(teeth(q), (8 - p) * .8 + 2)
        # The gable of the cut corner has its ridge along the diagonal.
        cut = np.where((p < 9) & (q < 9), 38.5 - np.abs(p - q) * .85, 0)
        h = np.maximum.reduce([np.full(p.shape, 35.), gl, gr, cut, np.minimum(25 + np.maximum(p, q) * .5, 35 + .9 * np.minimum(p, q))])
        return np.where(p + q < 4, np.nan, h)
    c.relief(0, 28, 0, 28, height)
    c.aircon(14, 14, 35, 2)
    c.b(18, 21, 13, 16, 35, 36.5, "metal", "same", "glass")
    # Signs: small ones over the windows, a large one over the door.
    for x in (31, 63, 95):
        for k in range(10):
            top = 296 + (x - 31) // 2 + k // 2
            for m in (x + k, 255 - x - k):
                c.over[top:top + 6, m] = (*(white if k in (3, 4, 6, 7) else red), 255)
    a, y0 = 114, 324
    c.over[y0:y0 + 14, a:a + 28] = (*red, 255)
    c.over[y0, a:a + 28] = (252, 112, 100, 255)
    for i, ch in enumerate("SHOP"):
        for k, v in enumerate(FONT[ch]):
            if v == "1":
                yy, xx = y0 + 2 + k // 3 * 2, a + 2 + i * 6 + (0, 1, 3)[k % 3]
                c.over[yy:yy + 2, xx:xx + (2 if k % 3 == 1 else 1)] = (*white, 255)
    return c


def village_hall(stage):
    """A hall with a steep roof, timber gables and a lower wing."""
    c = House(stage, 39, 89, 95)
    if stage == 2:
        c.floor(0, 27, 0, 20.5).floor(6.5, 20.5, -8.5, 0)
        for x, y in ((9.5, 83), (32.5, 88), (38.5, 89.5), (41.5, 88), (47.5, 85), (53.5, 82), (59.5, 79)):
            c.put(x, y, 1, 1, 5, "alt")
        return c
    left = beams((13, 18))
    left.glass(1.5, 4.5, 2, 9, 2, 3).glass(9.5, 12.5, 13.75, 16, 3, 1).glass(14, 18, 14, 21, 3, 3).glass(20.5, 23.5, 14, 18, 2, 2).glass(24.5, 27, 8, 12, 2, 2)
    left.r(9, 13, 13.25, 13.75, "alt", T).r(13.5, 18.5, 13.5, 14, "alt", T).r(20, 24, 13.5, 14, "alt", T).r(1, 5, 1.5, 2, "alt", T)
    left = Painted(left, [(1, 9, 8, 13), (7, 13.75, 13, 21.5), (26, 13.75, 19, 21.5)])
    right = Wall("alt").r(0, 99, 0, .75, "alt", L).win(1, 4.25, 1.5, 9.5, 2, 4, border=True, wide=.25)
    right.r(9.5, 14, 0, 7.5, "alt", L).r(9.5, 10, 0, 7.5, "alt", R).r(9.75, 13.5, 0, 1.5, "alt", T).r(10.75, 13.25, 1.5, 7, "wood").r(11, 12, 4, 6.5, "glass").r(12.25, 13, 4, 6.5, "glass").r(12, 12.25, 1.5, 7, "wood", L)
    right.win(16, 20, 1.5, 8, 3, 3, border=True, wide=.25)
    wl = beams((9.5,))
    wl.r(0, 3.25, 0, 8.5, "alt").win(.75, 3.5, 1.5, 8, 2, 3, border=True, wide=.25).r(4, 13.5, 0, 9, "alt", "other").r(4.25, 9, 0, 9, "wood").glass(4.5, 8.75, .5, 8.75, 3, 3)
    wl = Painted(wl, [(2, 10.5, 6, 14.5), (12, 10.5, 8, 14.5)])
    wr = Wall("alt").r(0, 99, 0, .75, "alt", L).win(1.5, 6, 2, 8, 3, 3, border=True, wide=.25)
    nothing = Wall(None), Wall(None)
    if stage:
        c.floor(0, 27, 0, 20.5)
        for p, q in ((26, 9), (26, 19.5), (18, 19.5)):
            c.b(p, p + 1, q, q + 1, 0, 6, "alt")
        c.shell(0, 6.5, 0, 20.5, 10.5, left, right, inner=nothing, floor=False)
        c.shell(6.5, 20.5, -8.5, 0, 10.5, wl, wr, gl=6.5, inner=nothing)
        return c
    c.shell(0, 29, 0, 20.5, 11.5, left, right, gl=[(0, 0), (16.5, 13.25), (29, 3)], floor=False)
    c.pitched(-2, 35.25, -1, 21.5, 10, 15, "q", trim="roof", where=lambda p, q: p < 29.25)
    c.shell(6.5, 20.5, -8.5, 1, 10.5, wl, wr, gl=6.5)
    c.pitched(6, 21, -9.25, 6, 9.75, 7.5, "q", trim="roof")
    for k in range(4):  # steps in front of the entrance
        c.b(11, 20, -10.5 + .75 * k, -8.5, .35 * k, .35 * k + .35, "main", "main", Wall("main", T))
    return c


def tea_house(stage):
    """A shop whose front is hidden behind carved blue boards."""
    c = House(stage, 34, 90, 95)
    if stage == 2:
        c.floor(0, 24, 0, 23.5)
        for p, q in ((22, 22), (22, 0), (0, 22), (0, 0)):
            c.b(p, p + 2, q, q + 2, 0, 9, Wall("alt").r(0, 9, 7.75, 8.25, "alt", T), "same", Wall("alt", T))
        return c
    for k in range(3):
        v = 2 - .7 * k
        c.b(-v, 24 + v, -v, 23.5 + v, .5 * k, .5 * k + .5, "wood", "same", Wall("wood", T))
    right = Wall("alt")
    for z in (14.5, 24, 33.75):
        right.win(1.5, 6.5, z, z + 7, 3, 2, border=True, deep=1, sill=.25).r(5, 5.75, z, z + 7, "wood").win(12, 21, z, z + 7, 5, 2, border=True, deep=1, sill=.25).r(16, 17, z, z + 7, "wood")
    for z in (22.5, 32.25):
        right.r(0, 99, z, z + 1.25, "wood").r(0, 99, z + 1, z + 1.25, "wood", T).r(0, 99, z, z + .25, "wood", L)
    right.r(0, 99, 9.5, 13.5, "wood").r(0, 99, 13, 13.5, "wood", T).r(0, 99, 9.5, 9.75, "wood", L).r(0, 99, 11.25, 11.5, "wood", L)
    right.r(5.5, 10.75, 1.5, 9, "alt", L).r(6, 10.25, 1.5, 8.5, "wood", L).glass(6.25, 8, 3, 8, 1, 2).glass(8.25, 10, 3, 8, 1, 2).r(5.5, 10.75, 1.5, 2.25, "alt", T)
    if stage:
        right.r(6.25, 10, 2.25, 8.5, "base")
    for u in (0, 22.5):
        right.r(u, u + 1, 0, 45, "wood").r(u + .75, u + 1, 0, 45, "wood", T)
    for z0, z1, tone in ((45, 49, None), (48.5, 49, T), (45, 45.25, L), (46.5, 46.75, L)):
        right.r(0, 99, z0, z1, "main", tone)
    left = Wall("alt").r(0, 1, 0, 50, "wood").r(23, 24, 0, 50, "wood").r(1, 19, 1.5, 9, "wood").r(1, 24, 1.5, 2, "wood", R)
    for u in (2, 8, 14):
        if stage:
            left.r(u, u + 4.25, 2.5, 8.5, "base")
        else:
            left.glass(u, u + 4.25, 2.5, 8.5, 2, 1)
    left.r(19.5, 23, 1.5, 9, "alt", "other").r(20, 22.5, 1.5, 8.5, "wood")

    def far():
        return Wall("alt").r(0, 99, 45, 49, "main").e(2, 24, 8, 5, 34, 41, None).e(2, 24, 8, 5, 24, 31, None)
    c.body(0, 24, 0, 23.5, 1, 49, left, right, rim=.75, mat="main", inner=(far(), far()), floor=False)
    if stage:
        for z in (1, 14, 26):
            c.floor(.5, 23.5, .5, 23, z)

    def board(q, points, low, windows=(), clock=None, u1=24.5):
        """A carved board in front of the wall: outline points (u, z), a dark inlay along its upper edge."""
        us, zs = zip(*points)
        wood, metal = MATS["wood"], MATS["metal"]

        def f(u, z, tone):
            v, w = (u + .5) / 4, z / 4
            out = np.where((w < np.interp(v, us, zs)) & (w >= low), wood[L], -1)
            on = out > 0
            out[on & (w >= np.interp(v, us, zs) - .75)] = wood[T]

            def inside(d):
                return np.minimum.reduce([np.interp(v + e, us, zs, left=0, right=0) for e in (-d, 0, d)]) - d - .5
            out[on & (w < inside(1.25)) & (w >= inside(1.75)) & (w > low + 2)] = metal[L]
            out[on & (w < low + .5)] = wood[R]
            for a, b, z0, z1 in windows:
                pane = (v >= a) & (v < b) & (w >= z0) & (w < z1)
                out[pane] = MATS["base"][0] if stage else MATS["glass"][L]
                out[(v >= a - .5) & (v < b + .75) & (w >= z0 - .5) & (w < z0)] = wood[T]
                out[(v >= b) & (v < b + .75) & (w >= z0) & (w < z1)] = wood[R]
                out[pane & (np.abs(v - (a + b) / 2) < .13)] = wood[R]
            if clock:
                d = np.hypot(v - clock[0], w - clock[1])
                out[d < clock[2]] = metal[L]
                out[(d < clock[2]) & (d > clock[2] - .6) & (v > clock[0])] = metal[T]
                out[(d < clock[2] - .7) & (np.abs(v - clock[0]) < .2) & (w > clock[1])] = MATS["alt"][T]
                out[(d < clock[2] - 1) & (np.abs(w - clock[1]) < .2) & (v < clock[0])] = MATS["alt"][T]
            return out
        c.wall(*c.at(int(4 * u1), int(4 * q)), *c.at(0, int(4 * q)), int(4 * low), 4 * 54, f, L, "back")
    board(-.25, [(0, 47.5), (7, 47.5), (7.1, 51.5), (16.5, 51.5), (16.6, 47.5), (24.5, 47.5)], 40, [(11, 14, 42, 48)])
    board(-.25, [(0, 32.5), (24.5, 32.5)], 21, [(18, 20.5, 25.5, 29.5), (5.5, 8, 25.5, 29.5)], (13, 26.5, 2.75))
    board(-1.5, [(1, 0), (3, 12), (3.1, 14), (11, 14), (11.1, 17), (20, 17), (20.1, 13), (27, 13)], 8, u1=27)
    if stage:
        return c
    c.aircon(4, 10, 48, 2)
    c.b(10, 16, 12, 17, 48, 51.5, Wall("alt").r(1, 2.5, 0, 51, "wood"), "alt", "roof")
    c.b(4, 7, 16, 19, 48, 49, "metal", "same", "glass")
    return c


SHOPSANDOFFICES = [corner_shop, village_hall, tea_house]
