"""Town buildings of the arctic climate, drawn with housekit. Units are pixels of the 1x sprite."""
import numpy as np
from blocks_arctic import LARGEOFFICEBLOCK, N_1X2_TALLOFFICEBLOCK, N_2X1_HOTEL, SHOPSANDOFFICES, TALLOFFICEBLOCK  # noqa: F401
from housekit import L, MATS, R, T, House, Painted, Wall, beams


def dormer(c, p, q, z, wide=6, deep=6, high=4, rise=2.5, sill="wood"):
    """A window in the roof that looks to the lower left."""
    f = Wall("alt").win(1.5, wide - 1.25, z + 1.5, z + high + .5, 2, 2, deep=.75, border=True, sill=0).r(1.25, wide - 1, z + 1, z + 1.5, sill, T)
    c.shell(p, p + wide, q, q + deep, z + high, f, Wall("alt"), gl=rise, z0=z - 2)
    c.pitched(p - .5, p + wide + .5, q - .5, q + deep, z + high - .25, rise + .5, "q")


def terrace(stage, floors):
    """A hipped house between brick corners."""
    c = House(stage, 31, 43, 47)
    top = 9 * floors + (0 if floors == 2 else 1)
    if stage == 2:
        c.floor(0, 26, 0, 18)
        spots = ((0, 0), (0, 16), (24, 0), (24, 16)) if floors == 2 else ((0, 0), (0, 16))
        for p, q in spots:
            c.b(p, p + 2, q, q + 2, 0, 7, Wall("main").r(0, 2, 6, 6.25, "main", T), "same", Wall("main", T))
        return c
    left, right = Wall("alt"), Wall("alt")
    for k in range(floors):
        z = 2 + 9 * k
        for u in (2, 10, 21):
            left.win(u, u + 4, z, z + 5.5, 2, 3, deep=.75, border=True, sill=0).r(u - .25, u + 4, z - .5, z, "wood", T).r(u, u + 4, z + 5.5, z + 5.75, "alt", T)
        for u in (1.25, 7.25, 13.25):
            right.win(u, u + 4, z, z + 5.5, 2, 3, deep=.75, border=True, sill=0).r(u - .25, u + 4, z - .5, z, "wood", T).r(u, u + 4, z + 5.5, z + 5.75, "alt", T)
        if k:
            left.band(z - 2, .5)
            right.band(z - 2, .5)
    left.r(15.75, 20.25, 0, 7, "wood", L).r(16.5, 19.5, 0, 6.5, "wood").r(17, 18, 2.75, 5.5, "glass").r(18.25, 19, 2.75, 5.5, "glass")
    left.r(17, 19, .75, 2.25, "wood", L).r(16.5, 16.75, 0, 6.5, "wood", T)
    if stage:
        left.r(16.5, 19.5, 0, 6.5, None)
    left.r(0, 99, 0, .75, "alt", "other")
    right.r(0, 99, 0, .75, "alt", T).r(0, 99, 0, .5, "alt", L)
    for f, n in ((left, 26), (right, 18)):
        for u in (0, n - 1):
            f.r(u, u + 1, 0, top, "main")
            f.e(u, u + .1, 1, 1, 0, 0, "main")
            for z in np.arange(1.25, top, 1.5):
                f.r(u, u + 1, z, z + .25, "main", "other")
    c.shell(0, 26, 0, 18, top, left, right)
    if stage:
        for p in (4, 10.5, 17, 22):
            c.b(p, p + 1, 0, 18, top - 1, top, "main", "same", Wall("main", T))
    else:
        c.pitched(-1.25, 27.25, -1.25, 19.25, top - .25, 7.5, "p", hip=(4, 8), eave="metal")
        if floors == 2:
            dormer(c, 4.5, 1.75, 19.75)
            dormer(c, 12.75, 1.75, 19.75)
        else:
            c.b(17, 18.5, 3, 4.5, 10, 20, "metal")
            c.b(16.75, 18.75, 2.75, 4.75, 18.5, 19.5, "metal", "same", Wall("metal", T))
    # A little brick roof over the door.
    c.layer()
    c.b(15.5, 20.5, -2, 0, 7.25, 8.25, "main", "same", Wall("main", T))
    c.b(15.75, 20.25, -1.5, 0, 0, .5, "alt", "same", Wall("alt", T))
    return c


LARGEHOUSES = [lambda s: terrace(s, 2), lambda s: terrace(s, 1)]


def church_(stage):
    """A steep roof with a gable of glass, a low nave behind it."""
    c = House(stage, 32, 48, 50)
    if stage == 2:
        c.floor(0, 11, 0, 26).floor(11, 23, 6, 21).floor(0, 11, 0, 26)
        wall = Wall("alt").e(4, 60, 4.25, .75, 0, 99, "metal", L)
        c.b(22, 23, 5.75, 20, 0, 7, wall, Wall("alt"), Wall("alt", T))
        c.b(8.5, 23, 19, 20, 0, 7, wall, Wall("alt"), Wall("alt", T))
        c.b(8.5, 9.5, 19, 23, 0, 7, "alt", "same", Wall("alt", T))
        c.b(11, 12.25, 6, 7.25, 0, 7.5, "alt", "same", Wall("alt", T))
        return c
    side = Wall("alt").r(0, 99, 0, .75, "alt", "other")
    for u in (3.5, 7.5):
        side.r(u, u + 1, 0, 99, "metal", L).r(u + .75, u + 1, 0, 99, "metal")
    nave = Wall("alt").r(0, 99, 0, .75, "alt", "other").r(0, 99, 11, 12, "alt", T if stage else L)
    for u in (2, 6.5, 11):
        nave.r(u, u + 1, 0, 99, "metal", L).r(u + .75, u + 1, 0, 99, "metal")
        nave.win(u + 1.5, u + 3.75, 4, 9.5, 1, 4, "metal", border=True, deep=.5)
    c.shell(11, 23, 6, 21, 12, nave, Wall("alt"), inner=(Wall("alt"), Wall("alt")))
    if not stage:
        c.floor(11, 23, 6, 21, 11.75, "roof")
        c.rim_(11, 23, 6, 21, 11.5, 12.25, .5, "alt")
        c.b(15, 18, 11, 14, 11.75, 12.75, "metal", "same", "glass")
    # Side walls of the hall and the deep porch between its two piers.
    c.b(4, 11, 0, 1, 0, 13, side, None, None)
    c.b(0, 4, 0, 4, 0, 13, side, Wall("alt").r(0, 9, 0, .75, "alt", L), None)
    c.b(0, 4, 22, 26, 0, 13, Wall("alt").r(0, 9, 0, .75, "alt", "other"), Wall("alt").r(0, 9, 0, .75, "alt", L), None)
    for k in range(4):
        v = .9 * k
        c.b(v, 4, 4, 22, 0, .3 + .3 * k, None, Wall("wood"), Wall("wood", T))
        c.b(v, v + .25, 4, 22, 0, .3 + .3 * k, None, Wall("wood", L), Wall("wood", R))
    screen = Wall("glass" if not stage else None)
    screen.e(4, 23, 1, .25, 0, 40, "metal") if not stage else None
    for u in (4, 8.25, 12.25, 16.5, 21):
        w = 1 if u != 12.25 else 1.5
        screen.r(u, u + w / 2, 0, 40, "metal", L).r(u + w / 2, u + w, 0, 40, "metal")
    screen.r(0, 40, 7.5, 8.5, "metal").r(0, 40, 8.25, 8.5, "metal", T).r(0, 40, 0, 1.5, "metal", L).r(0, 40, 16.5, 17, "metal")
    if not stage:
        screen.r(9.25, 12.25, 1.25, 7.5, "glass").r(13.75, 16.5, 1.25, 7.5, "glass").r(10.6, 10.85, 1.25, 7.5, "metal").r(15, 15.25, 1.25, 7.5, "metal").r(11.25, 11.5, 3.5, 5, "metal", T).r(14.25, 14.5, 3.5, 5, "metal", T)

    def roofline(q, off=0):
        return 13 - off + 17.5 * (1 - np.abs(q - 13) / 13)

    def glass(u, z, tone):
        out = np.array(screen(u, z, tone))
        out[z / 4 > roofline((u + .5) / 4, 2)] = -1
        return out
    c.wall(*c.at(16, 0), *c.at(16, 104), 4, 130, glass, R)
    if stage:
        c.floor(4, 11, 2, 24, .1)

    def board(u, z, tone):
        q = (u + .5) / 4
        t = roofline(q)
        out = np.where((z / 4 < t) & (z / 4 > t - 5.5), MATS["main"][R], -1)
        out[(out > 0) & (z / 4 < t - 5)] = MATS["main"][T]
        out[(out > 0) & (z / 4 > t - .8)] = MATS["main"][L]
        out[(z / 4 < 12.5)] = -1
        return out
    # The soffit behind the board, seen on the right half only.
    for k in range(1, 14):
        c.wall(*c.at(k, 52), *c.at(k, 104), 50, 124, lambda u, z, tone: np.where((z / 4 < roofline(13 + u / 4) - 1) & (z / 4 > roofline(13 + u / 4) - 5.6), MATS["main"][L], -1), R)
    c.wall(*c.at(0, 0), *c.at(0, 104), 50, 124, board, R)
    hold, c.stage = c.stage, 0
    c.pitched(-.5, 12, -1, 27, 11.75, 18.75, "p")
    c.stage = hold
    if not stage:
        c.b(0, .5, 12.75, 13.25, 30, 36.5, "metal", "metal", "metal")
        c.b(0, .5, 11.75, 14.25, 34, 34.75, "metal", "metal", Wall("metal", T))
    return c


CHURCH = [church_]


def lodge(stage):
    """Two crossed gables, a bay with a third one, a porch with a tiled floor."""
    c = House(stage, 27, 31, 47)
    if stage == 2:
        c.floor(0, 8, 0, 17).floor(-4, 0, 1, 11).floor(-3.5, 0, 9.5, 17)
        for p, q in ((0, 0), (7, 0), (-3.5, 9.5)):
            c.b(p, p + 1, q, q + 1, 0, 7, "alt")
        return c
    left = Wall("alt").r(0, 99, 0, .75, "alt", "other")
    left.win(2, 5.5, 7.5, 11, 2, 2, border=True, deep=.5, wide=.25).win(1, 4.5, 1.75, 5.25, 2, 2, border=True, deep=.5, wide=.25)
    right = Wall("alt").r(0, 99, 0, .75, "alt", L)
    right.win(3, 7, 8.25, 12, 3, 2, border=True, deep=.5, wide=.25).win(1, 4, 1.5, 5, 2, 2, border=True, deep=.5).r(5.5, 8.5, .5, 6, "wood", L).r(5.75, 8.25, .5, 5.75, "wood").glass(6.25, 7.75, 3, 5.25, 2, 2, "wood", False)
    bay = Wall("alt").r(0, 99, 0, .75, "alt", L)
    bay.win(2.5, 6, 9, 12.5, 2, 2, border=True, deep=.5, wide=.25).win(2.5, 6.25, 1.75, 5.25, 3, 2, border=True, deep=.5, wide=.25)
    c.shell(0, 8, 0, 16.5, 13.5, left, right, gl=3, gr=[(0, 0), (5, 3), (10, 0), (17, 0)], edge="wood")
    c.shell(-3.5, 6, 9.5, 17, 13, Wall("alt").r(0, 99, 0, .75, "alt", "other"), bay, gr=3, floor=stage > 0, edge="wood")
    if stage:
        c.floor(-3.5, 0, 1, 9.5)
        return c
    c.pitched(-.5, 8.5, -.5, 17, 13.25, 3.25, "q", trim="wood")
    c.pitched(-.5, 4.5, -.5, 10.5, 13.25, 3.25, "p", trim="wood", where=lambda p, q: p < 4.4)
    c.pitched(-4, 4.5, 9, 17.5, 12.75, 3.25, "p", trim="wood")
    c.b(3.25, 5, 9, 10.75, 15, 19.5, "alt")
    c.b(3.75, 4.5, 9.5, 10.25, 19.5, 19.75, "alt", "same", "base")
    # Porch.
    c.b(-4.5, 0, 0, 10.5, 0, .5, "main", "main", Wall("main", T).r(-99, 99, 0, 0, "main"))
    for q in (3, 5.5, 8):
        c.wire([(-4.5, q, .5), (0, q, .5)], "main", R)
    c.wire([(-2.25, 0, .5), (-2.25, 10.5, .5)], "main", R)
    for q in (1, 9.25):
        c.b(-4, -3.25, q, q + .75, .5, 6.5, "wood")
    c.rail(-4, 1.75, -4, 5.5, .5, 2, 1, "wood")
    c.surface(-4.75, 0, 0, 10.75, lambda p, q: 9.5 + .6 * p, lambda p, q: np.where(p < -4.4, MATS["wood"][T], np.where((q < .3) | (np.abs(p + 2.4) < .15), MATS["roof"][T], MATS["roof"][R])))
    c.b(-4.75, -4.5, 0, 10.75, 6, 6.75, None, "wood", None)
    return c


def stairs(c, p0, p1, q0, q1, high, mat="alt"):
    """Steps that climb along q to a wall on the right, with cheeks and rails."""
    n = max(int(high * 2), 2)
    d = (q1 - q0) / n
    for k in range(n):
        c.b(p0, p1, q0 + k * d, q1, k * high / n, (k + 1) * high / n, mat, mat, Wall(mat, T))
    for p in (p1 - .5, p0):
        c.surface(p, p + .5, q0, q1, lambda a, b: 2 + high * (b - q0) / (q1 - q0), lambda a, b: np.full(a.shape, MATS[mat][T]))
        for q in np.arange(q0, q1, 1.5):
            c.b(p, p + .5, q, q + .5, 0, 2 + high * (q - q0) / (q1 - q0), mat)


def finials(c, spots):
    for p, q, z in spots:
        c.b(p - .25, p + .5, q - .25, q + .5, z - .5, z + 1.5, "wood")
        c.b(p, p + .25, q, q + .25, z + 1.5, z + 2.25, "wood", "same", Wall("wood", T))


def gingerbread(stage):
    """Timber frame with two gables side by side and an outside stair under a tiled canopy."""
    c = House(stage, 40, 35, 47)
    if stage == 2:
        c.floor(0, 17, 0, 10).floor(11.5, 18.5, -3.5, 3).floor(16.25, 18.75, -7, 0)
        for p, q in ((0, 0), (9, 0), (0, 9)):
            c.b(p, p + 1, q, q + 1, 0, 6, "alt")
        return c
    left = beams((7.75, 12.5))
    left.r(0, .75, 0, 99, "wood").r(9.5, 10.25, 0, 7.75, "alt", R).r(16.5, 17, 0, 99, "wood")
    left.glass(2, 4.5, 1.5, 6.25, 2, 2).glass(6, 8.5, 0, 6.25, 1, 1).r(6.25, 8.25, 0, 3, "wood", L).r(7.5, 8, 2.75, 3, "metal", T)
    left.glass(4.5, 6.75, 13.75, 17, 2, 2).glass(11.75, 14.25, 14, 18, 2, 2).glass(3, 5.5, 9, 12, 2, 2)
    left = Painted(left, [(1, 8.5, 2.75, 12.5), (8, 12.5, 6, 8.5), (9, 8.5, 10.5, 12.5), (1, 13.5, 3.5, 16), (9.5, 13.25, 11, 16.5), (16, 13.25, 14.75, 16.5), (13, 1, 11, 7.5)])
    right = Wall("alt").r(0, 99, 0, 1, "alt", L).r(0, .75, 0, 99, "wood").r(9.5, 10, 0, 99, "wood", L)
    right.win(1.75, 4.25, 8.75, 12.5, 2, 2, border=True, deep=.25, wide=.25).win(5.75, 9, 9, 13, 2, 2, border=True, deep=.25, wide=.25)
    right.win(1.75, 4.5, 1.75, 6, 2, 2, border=True, deep=.25, wide=.25).win(5.75, 9, 2, 6.25, 2, 2, border=True, deep=.25, wide=.25)
    line = [(0, 0), (6, 4), (7.5, 2.5), (12.5, 6), (17, 3)]
    c.shell(0, 17, 0, 10, 15, left, right, gl=line, inner=(left, Wall("alt")), edge="wood")
    if stage:
        c.b(17.5, 18.5, -1, 0, 0, 10, "alt")
        c.floor(11.5, 18.5, -3.5, 0).floor(16.25, 18.75, -7, 0)
        return c

    def height(p, q):
        return 15 + np.interp(p, [-.75, 6, 7.5, 12.5, 17.5], [-.25, 4.25, 2.75, 6.25, 2.75])

    def cover(p, q):
        out = np.where((p < 6) | (p > 7.5) & (p < 12.5), MATS["roof"][R], MATS["roof"][L])
        out[(np.abs(p - 7.3) < .3)] = MATS["roof"][L]
        out[(np.abs(p - 6) < .2) | (np.abs(p - 12.5) < .2)] = MATS["roof"][T]
        out[(q < -.2) | (p < -.45)] = MATS["wood"][T]
        return out
    c.surface(-.75, 17.5, -.5, 10.5, height, cover)
    edge = Wall("wood")
    c.wall(*c.at(70, -2), *c.at(-3, -2), 56, 90, lambda u, z, tone: np.where((z / 4 < height(u / 4 - .75, 0)) & (z / 4 > height(u / 4 - .75, 0) - .8), edge(u, z, tone), -1), L, "back")
    c.b(-.75, -.5, -.5, 10.5, 14, 14.75, None, "wood", None)
    finials(c, [(12.5, -.5, 21), (12.5, 10, 21), (6, -.5, 19), (6, 10, 19)])
    # The stair with its landing and canopy.
    c.b(11.5, 18.5, -3.5, 0, 0, 3, Wall("alt").r(1, 3.5, 0, 2.5, "wood", L), "alt", Wall("alt", T))
    stairs(c, 16.25, 18.5, -7.5, -3.5, 3)
    c.rail(11.5, -3.5, 16, -3.5, 3, 2, 1, "alt")
    for p, q in ((11.5, -3.5), (15.75, -3.5), (17.75, -3.5), (17.75, -.75)):
        c.b(p, p + .75, q, q + .75, 3, 8, "alt")
    c.surface(11, 19, -4, 0, lambda p, q: 9 + .3 * q, lambda p, q: np.where((q < -3.7) | (p < 11.3) | (p % 1.75 < .25), MATS["main"][R], MATS["main"][T]))
    c.b(11, 19, -4, -3.75, 7.1, 7.75, "main", "same", None)
    return c


def cottage(stage, mirror=False):
    """A stone cottage with a lean-to. `mirror` swaps left and right."""
    c = House(stage, *((34, 31) if mirror else (29, 35)), 47)
    long_, a0, a1, out = (12, 1, 11, 5) if mirror else (17, 5.5, 15.5, 5.5)

    def swap(p0, p1, q0, q1):
        return (q0, q1, p0, p1) if mirror else (p0, p1, q0, q1)
    along = "q" if mirror else "p"
    if stage == 2:
        c.floor(*swap(0, long_, 0, 10)).floor(*swap(a0, a1, -out, 0))
        spots = ((0, 0), (5.5, 0)) if not mirror else ((0, 0), (0, 9))
        for p, q in spots:
            c.b(*swap(p, p + 1, q, q + 1), 0, 6, "alt")
        c.b(*swap(a1 - 4, a1 - 3, -out, 3), 0, 1, "alt")
        return c

    def stone(n, door, windows, low=2.25):
        f = Wall("alt").r(0, 99, 0, .75, "alt", "other")
        for u in windows:
            f.win(u, u + 1.75, low, low + 2.25, 1, 2, "alt", deep=.25, border=False, wide=.25).r(u - .25, u + 2, low + 2.25, low + 2.75, "alt", T)
        if door is not None:
            f.r(door - .25, door + 2.25, 0, 4.25, "alt", "other").r(door, door + 2, 0, 4, "base").r(door + .25, door + .5, 0, 4, "metal", L)
        return f
    gable, side = stone(10, 5, (1.75, 8)), stone(long_, None, () if mirror else (3,))
    end, long = stone(out, 2, ()), stone(10, None, (2, 5.75), 1.75)
    if mirror:
        c.shell(*swap(0, long_, 0, 10), 6, gable, side, gl=3.75)
        c.shell(*swap(a0, a1, -out, 0), 4, end, long, gl=[(0, 0), (out, 2)], inner=(Wall("alt"), Wall("alt")))
    else:
        c.shell(*swap(0, long_, 0, 10), 6, side, gable, gr=3.75)
        c.shell(*swap(a0, a1, -out, 0), 4, long, end, gr=[(0, 0), (out, 2)], inner=(Wall("alt"), Wall("alt")))
    if stage:
        return c
    c.pitched(*swap(-.25, long_ + .25, -.5, 10.5), 5.75, 4, along)
    a, b = MATS["roof"], MATS["alt"]
    front = a[R] if mirror else a[L]

    def lean(p, q):
        if mirror:
            p, q = q, p
        out = np.full(p.shape, front)
        out[p < a0] = a[T]
        out[q > -.35] = b[T]
        return out
    c.surface(*swap(a0 - .25, a1 + .25, -out - .25, .1), lambda p, q: 4 + 2.25 / out * ((p if mirror else q) + out), lean)
    if not mirror:
        c.b(3.5, 5.5, 4, 5.5, 8, 14.5, "main")
        c.b(4, 5, 4.4, 5.1, 14.5, 14.75, "main", "same", "base")
    return c


def villa(stage):
    """A tall house with a lower wing and a conservatory; only its finished state is used."""
    if stage:
        return None
    c = House(stage, 33, 30, 47)
    plain = Wall("alt").r(0, 99, 0, .75, "alt", "other")
    right = Wall("alt").r(0, 99, 0, .75, "alt", L).win(4, 8, 8.5, 12.5, 3, 2, border=True, deep=.25, wide=.25).r(4, 8, 12.5, 12.75, "alt", T)
    c.shell(0, 13, 0, 10, 13, plain, right, gr=4)
    c.pitched(-.5, 13.5, -.75, 10.75, 12.75, 4.5, "p", trim="alt", eave="alt")
    wl = Wall("alt").r(0, 99, 0, .75, "alt", "other").glass(1.5, 6.75, 1, 5.25, 4, 1)
    wr = Wall("alt").r(0, 99, 0, .75, "alt", L).win(3, 7, 5.25, 8.25, 3, 2, border=True, deep=.25, wide=.25).glass(3, 8.5, .75, 4, 4, 1)
    c.shell(4, 12, -8, 1, 6, wl, wr, gr=4)
    c.pitched(3.5, 12.5, -8.75, 1.75, 5.75, 4.5, "p", trim="alt", eave="alt")
    g = Wall("glass").r(0, 99, 0, .75, "alt").e(0, 20, 2.25, .5, 0, 9, "alt").r(0, 99, 3.25, 3.5, "alt")
    c.b(-2, 0, 1.5, 11, 0, 5, g, g, None)
    c.surface(-2.5, 0, 1, 11.5, lambda p, q: 6.25 + .6 * p, lambda p, q: np.where((q < 1.3) | (p < -2.2), MATS["roof"][R], np.where(q % 2.25 < .25, MATS["roof"][R], MATS["roof"][T])))
    c.b(-2.5, -2.25, 1, 11.5, 4.1, 4.75, "roof", "roof", None)
    return c


def tall_timbered(stage):
    """One narrow gable of timber frame with steps up to the door; only its finished state is used."""
    if stage:
        return None
    c = House(stage, 35, 31, 47)
    left = beams((7, 13))
    left.r(0, .75, 0, 99, "wood").r(10.5, 11, 0, 99, "wood")
    left.glass(1.5, 4.5, 1.25, 5.75, 2, 2).glass(5.25, 8.5, 8.5, 12, 3, 2).glass(4.5, 7, 14.25, 17.25, 2, 2)
    left.r(6.5, 9.5, 2, 6.75, "alt", R).r(7, 9, 2, 6.5, "wood", L).glass(7.25, 8.75, 4, 6, 2, 1, "wood", False).r(8.25, 8.5, 3.5, 3.75, "metal", T)
    left = Painted(left, [(1, 7.75, 3.25, 13), (10.25, 7.75, 9, 13), (1.25, 13.75, 3, 16.25), (9.5, 13.75, 8, 16.75)])
    right = Wall("alt").r(0, 99, 0, 1, "alt", L).r(0, .75, 0, 99, "wood").r(9.5, 10, 0, 99, "wood", L)
    right.win(6.5, 9, 9.5, 13.5, 2, 2, border=True, deep=.25, wide=.25).win(1.75, 4.5, 9.25, 13.25, 2, 2, border=True, deep=.25, wide=.25)
    right.win(2.5, 5.25, 2, 6, 2, 2, border=True, deep=.25, wide=.25).win(6.5, 9.25, 2, 6, 2, 2, border=True, deep=.25, wide=.25)
    c.shell(0, 11, 0, 10, 15.5, left, right, gl=5)
    c.pitched(-.75, 11.75, -.5, 10.5, 15, 5.25, "q", trim="wood", eave="wood")
    finials(c, [(5.5, -.5, 20.25), (5.5, 10, 20.25)])
    stairs(c, 6.5, 9.5, -8, 0, 2)
    return c


HOUSES = [lodge, gingerbread, cottage, lambda s: cottage(s, True), villa, tall_timbered]
