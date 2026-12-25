"""Town buildings of the tropical climate, drawn with housekit. Units are pixels of the 1x sprite."""
import numpy as np
from blocks_tropical import CHURCHES, FLATS, N_1X2_TALLOFFICEBLOCK, NOTHING, TALLOFFICEBLOCK  # noqa: F401
from housekit import L, MATS, R, T, House, Wall


# --- houses with gardens ---
def garden_wall(c, p, q, gaps, back=(32, 32)):
    """The wall round the lot. p, q: its front corner; gaps: (start, end) of the drive in the front left and front right wall;
    back: how much of the far walls stands, counted from the outer corners in front."""
    def piece(p0, p1, q0, q1):
        if p1 - p0 > .1 and q1 - q0 > .1:
            wide = p1 - p0 > q1 - q0
            a, b = (0, .25) if wide else (.25, 0)
            c.b(p + p0, p + p1, q + q0, q + q1, 0, 4.25, "alt")
            c.b(p + p0 - a, p + p1 + a, q + q0 - b, q + q1 + b, 4.25, 5, "alt", "same", Wall("alt", T))
    a, b = gaps[0] or (32, 32)
    piece(1, a, .25, 1.75)
    piece(b, 31, .25, 1.75)
    a, b = gaps[1] or (32, 32)
    piece(.25, 1.75, 1, a)
    piece(.25, 1.75, b, 31)
    piece(30.25, 31.75, 0, back[0])
    piece(0, back[1], 30.25, 31.75)
    for a, b in ((0, 0), (29, 0), (0, 29)):
        c.b(p + a, p + a + 3, q + b, q + b + 3, 0, 6, "alt")
        c.b(p + a - .25, p + a + 3.25, q + b - .25, q + b + 3.25, 6, 6.75, "alt", "same", Wall("alt", T))


def shutters(f, u, z, high, frame=1., stage=0):
    """Glass on both sides of a pair of blue shutters; a hole in the wall as long as the house is not finished."""
    if stage:
        f.r(u, u + 3.25, z, z + high, None)
    else:
        f.glass(u, u + 3.25, z, z + high, 1, 1, "alt").r(u + 1, u + 2.25, z, z + high, "wood").r(u + 1.5, u + 1.75, z, z + high, "wood", L)
        f.r(u + 1, u + 2.25, z + high - .25, z + high, "wood", T)
    if frame:
        f.r(u + 3.25, u + 3.25 + frame, z, z + high, "alt", "other").r(u - .25, u + 3.25 + frame, z - .75, z, "alt", T)
    return f


def door(f, u, high, stage, wide=2.25, side=.5):
    f.r(u, u + wide + side, 0, high + .25, "alt", "other")
    if stage:
        return f.r(u, u + wide, 0, high, None)
    m = u + wide / 2
    return f.r(u, u + wide, 0, high, "wood").r(m, m + .25, 0, high, "wood", L).r(m - .75, m - .5, 2.25, 2.75, "alt", T).r(u, u + wide, high - .25, high, "wood", T)


def rafters(c, lines, places, along="q"):
    """Slanting beams of an unfinished roof: lines [(a, z), ...] across, one set per place."""
    c.layer()
    for v in places:
        for (a, za), (b, zb) in zip(lines, lines[1:]):
            c.beam(*(((a, v, za), (b, v, zb)) if along == "q" else ((v, a, za), (v, b, zb))), "wood", (T, T, R, R, L))


def garage_house(stage):
    """Two storeys, a wide gate, flower boxes."""
    c = House(stage, 32, 38, 47)
    if stage == 2:
        c.floor(0, 18, 0, 22)
        c.b(0, 7, 0, 1.5, 0, 2, "alt")
        return c.b(0, 1.5, 0, 10, 0, 2, "alt")
    left = Wall("alt").r(0, 99, 0, .5, "alt", "other")
    for u in (4.75, 13):
        shutters(left, u, 11.25, 3.75, stage=stage)
    left.r(13.75, 14.5, 0, 6.25, "alt", R).r(4, 13.75, 0, 6.25, "metal", L)
    for k in range(5):
        left.r(4.5 + 2 * k, 5.5 + 2 * k, 0, 5.75, "wood").r(4.5 + 2 * k, 4.75 + 2 * k, 0, 5.75, "wood", R)
    left.r(4, 13.75, 5.75, 6.25, "metal", R)
    right = Wall("alt").r(0, 99, 0, .5, "alt", L)
    for u in (3, 12, 17.5):
        shutters(right, u, 11.75, 3.5, .75, stage)
        shutters(right, u, 2.75, 3.5, .75, stage)
    if stage:
        left.r(4, 13.75, 0, 5.75, None)
    c.shell(0, 18, 0, 22, 15.5, left, right, gl=4.75, inner=(Wall("alt").r(5, 8, 9, 13, None), Wall("alt").r(4, 8, 9, 14, None).r(13, 17, 9, 14, None)))
    if stage:
        rafters(c, [(0, 15.25), (9, 20), (18, 15.25)], (6, 16))
    for u in (3, 17.5):
        c.b(-1.25, 0, u - .25, u + 4.25, 9.25, 11, "main", "same", Wall("main", T))
    if stage:
        return c
    c.pitched(-1, 19, -1, 23, 15, 5.25, "q")
    garden_wall(c, -9, -9, ((13, 24), None), (15, 10))
    return c


def porch_house(stage):
    """The roof reaches down over the front door."""
    c = House(stage, 27, 39, 47)
    if stage == 2:
        c.floor(3, 21, 0, 19).floor(0, 3, 0, 4)
        c.b(19.5, 21, 0, 9, 0, 2, "alt")
        return c.b(18, 21, 0, 1.5, 0, 2, "alt")
    left = Wall("alt").r(0, 99, 0, .5, "alt", "other")
    for u in (8, 16.25):
        shutters(left, u, 4.5, 3.75, stage=stage)
    front = door(Wall("alt").r(0, 99, 0, .5, "alt", L), .75, 5.25, stage)
    right = Wall("alt").r(0, 99, 0, .5, "alt", L)
    for u in (7, 13.25):
        shutters(right, u, 5.75, 3.25, .75, stage)
    far = Wall("alt").r(5, 9, 5, 9, None)
    if stage:
        c.floor(3, 21, 0, 19).floor(0, 3, 0, 4)
    c.shell(0, 21, 0, 19, 10, left, Wall(None), gl=[(0, 0), (10.5, 5), (21, 0)], inner=(far, far), floor=False)
    c.shell(3, 3.5, 0, 19, 11.25, Wall(None), right, inner=NOTHING, floor=False)
    c.shell(0, 3, 0, 4, 10, Wall(None), front, inner=NOTHING, floor=False)
    if stage:
        rafters(c, [(3, 11), (10.5, 15), (21, 10)], (5, 13))
        return c
    c.pitched(-1, 22, -1, 20, 9.5, 5.5, "q", where=lambda p, q: (p > 2) | (q < 4.75))
    garden_wall(c, -10.5, -5.5, (None, (12, 22)), (6, 21))
    return c


def bungalow(stage):
    """One storey on a red plinth."""
    c = House(stage, 36, 40, 47)
    if stage == 2:
        c.floor(0, 20, 0, 13)
        for v in ((0, 20, 0, 1.5), (0, 1.5, 0, 3.5), (18.5, 20, 0, 2)):
            c.b(*v, 0, 2, "main")
        return c
    plinth = [Wall("alt").r(0, 99, 0, 3, "main").r(0, 99, 2.75, 3.5, "metal") for _ in range(2)]
    left, right = plinth
    for u in (2, 10, 16):
        shutters(left, u, 4, 3.25, 0, stage).r(u - .25, u + 3.5, 3.5, 4, "alt", T)
    door(right, 3.75, 5.5, stage)
    shutters(right, 8, 4, 3, 0, stage).r(7.75, 11.5, 3.5, 4, "alt", T)
    c.shell(0, 20, 0, 13, 9, left, right, gr=3.75, inner=(Wall("alt").r(5, 9, 4, 8, None), Wall("alt")))
    if stage:
        rafters(c, [(0, 8.75), (6.5, 12.5), (13, 8.75)], (6, 13), "p")
    c.pitched(-.5, 20.25, -.75, 13.75, 8.5, 4.25, "p")
    return c


def terrace_house(stage):
    """One great sloping roof with a sheltered terrace behind its ridge."""
    c = House(stage, 46, 36, 47)
    if stage == 2:
        c.floor(0, 24, 0, 14)
        c.b(0, 1.5, 9, 14, 0, 2, "alt")
        return c.b(0, 13, 12.5, 14, 0, 2, "alt")
    left = Wall("alt").r(0, 99, 0, .5, "alt", "other")
    for u in (6.75, 12.75, 18.75):
        shutters(left, u, 8, 3.25, stage=stage)
    shutters(left, 1.25, 2.75, 3.25, .75, stage)
    door(left, 10, 5.5, stage, 2.75, .75)
    right = Wall("alt").r(0, 99, 0, .5, "alt", L)
    for u in (1, 9):
        shutters(right, u, 10, 3.25, .75, stage)
    door(right, 2.75, 5.5, stage)
    line = [(0, 0), (16, 7.75), (16.01, 1.75), (24, 1.75)]
    c.shell(0, 24, 0, 14, 13.25, left, right, gl=line, inner=(Wall("alt").r(17, 22, 0, 15, None), Wall("alt")))
    for u in (1, 9):
        c.b(-1.25, 0, u - .25, u + 4.25, 7.75, 9.25, "amber", "same", Wall("amber", T))
    if stage:
        rafters(c, [(0, 13), (16, 20.75)], (2, 5.5, 9, 12.5))
        return c
    c.floor(16, 24, 0, 14, 12)
    c.rim_(16, 24, 0, 14, 12, 15, 1, "alt", "Llr")
    c.surface(-1, 16.25, -.75, 14.5, lambda p, q: 13.25 + 7.75 * p / 16, lambda p, q: np.where((p > 15.9) | (q < -.45), MATS["roof"][T], MATS["roof"][R]))
    c.b(-1, -.75, -.75, 14.5, 12, 12.75, None, "roof", None)
    garden_wall(c, -4, -18, ((9, 20), None), (19, 4))
    return c


HOUSES = [garage_house, porch_house, bungalow, terrace_house]


# --- shanty towns: huts under sheets of corrugated iron ---
def sheet_roof(c, p0, p1, q0, q1, height, tone, grooves="q", seam=1.5):
    """Corrugated iron: a groove at every step along q (or p), so that they run down the slope."""
    m = MATS["roof"]

    def cover(p, q):
        out = np.full(p.shape, m[tone])
        out[(q if grooves == "q" else p) % seam < .25] = m[L if tone == R else R]
        return out
    c.surface(p0, p1, q0, q1, height, cover)


def spot(c, x, y):
    """p and q of a point on the ground."""
    a, b = c.fx / 4 - x, 2 * (c.fy / 4 - y)
    return (b + a) / 2, (b - a) / 2


def hut(c, x, y, dp, dq, left, right, z0, z1, over=.75, tone=R, mat="alt", down="p"):
    """A hut whose roof falls to the right (down="p") or to the left. x, y: its lowest corner on the picture;
    z0, z1: the low and the high side of the roof."""
    p, q = spot(c, x, y)
    if down == "p":
        c.shell(p, p + dp, q, q + dq, z0, left, right, gl=[(0, 0), (dp, z1 - z0)], floor=False, mat=mat)
        sheet_roof(c, p - over, p + dp + over / 2, q - over, q + dq + over, lambda a, b: z0 + (z1 - z0) * (a - p) / dp, tone)
    else:
        c.shell(p, p + dp, q, q + dq, z0, left, right, gr=[(0, 0), (dq, z1 - z0)], floor=False, mat=mat)
        sheet_roof(c, p - over, p + dp + over, q - over, q + dq + over / 2, lambda a, b: z0 + (z1 - z0) * (b - q) / dq, tone, "p")
    return p, q


def planks(mat, n, tone=L):
    f = Wall(mat)
    for u in np.arange(1.5, n, 1.5):
        f.r(u, u + .25, 0, 20, mat, tone)
    return f


def opening(f, u0, u1, high, mat):
    """A dark doorway with a light post."""
    return f.r(u0, u1 + .75, 0, high + .25, mat, "other").r(u0, u1, 0, high, "metal", L)


def ragged(points):
    """Is a point inside this outline?"""
    points = np.array(points, float)

    def inside(a, b):
        out = np.zeros(a.shape, bool)
        for (a0, b0), (a1, b1) in zip(points, np.roll(points, -1, 0)):
            if b0 != b1:
                out ^= ((b0 > b) != (b1 > b)) & (a < (a1 - a0) * (b - b0) / (b1 - b0) + a0)
        return out
    return inside


def torn(c, p, q, points, height):
    """A hole in a roof, with a light edge."""
    inside = ragged(points)
    size = np.array(points).max(0) + 1
    c.surface(p, p + size[0], q, q + size[1], lambda a, b: np.where(inside(a - p, b - q), height(a, b) + .05, np.nan),
              lambda a, b: np.where(inside(a - p - .3, b - q - .3), MATS["metal"][L], MATS["roof"][T]))


def red_huts(c):
    hut(c, 41, 34, 10.5, 8.5, opening(planks("main", 11, R), 7, 9.25, 4.75, "main"), planks("main", 9), 2.5, 7.75, mat="main")
    p, q = spot(c, 24, 36)
    c.b(p, p + 8, q, q + 4, 0, 6, planks("main", 8, R), planks("main", 4), Wall("main", T))
    sheet_roof(c, p - .25, p + 7.75, q - 7, q + 2.5, lambda a, b: 1.75 + 4.5 * (b - q + 7) / 9.5, L, "p")
    for a in (0, 7):
        c.b(p + a, p + a + .5, q - 6.5, q - 6, 0, 1.75, "main")


def three_huts(c):
    hut(c, 50, 36, 10.5, 8.5, planks("alt", 11, R), planks("alt", 9), 3, 8.5)
    p, q = spot(c, 17, 37)
    f = planks("main", 8, R)
    c.shell(p, p + 8, q, q + 6, 3.5, f, planks("main", 6), gr=[(0, 0), (6, 2.5)], floor=False, mat="main")

    def slope(a, b):
        return 3.5 + .5 * (b - q)
    sheet_roof(c, p - .75, p + 8.75, q - .75, q + 10.5, slope, L, "p")
    torn(c, p, q, [(2.5, -.5), (8.2, -.5), (8, 1.5), (5.5, 2), (5, 4.5), (3.25, 5), (3.5, 2.25), (2, 1)], slope)
    hut(c, 34, 44, 10.5, 8, opening(planks("pale", 11, R), 7, 9.25, 5, "pale"), planks("pale", 8), 6.25, 11.75, mat="pale")


def farmhouse(c):
    p, q = spot(c, 41, 35)
    c.shell(p, p + 21, q, q + 13, 7.25, opening(planks("alt", 21, R), 3.5, 6, 5.75, "alt"), planks("alt", 13), gl=[(0, 0), (10.5, 5), (21, 0)], floor=False)
    sheet_roof(c, p + 10.5, p + 22, q - .75, q + 13.75, lambda a, b: 12.25 - 5 * (a - p - 10.5) / 10.5, L)
    sheet_roof(c, p - 1, p + 10.75, q - .75, q + 13.75, lambda a, b: 7.25 + 5 * (a - p) / 10.5, R)
    c.b(p - 6, p, q + 4, q + 7, 0, 5, planks("main", 6, R), planks("main", 3), Wall("main", T))
    hut(c, 25, 41, 9.75, 8.5, opening(planks("alt", 10, R), 5.5, 7.5, 5.25, "alt"), planks("alt", 9), 3, 8.25)


def torn_hut(c):
    hut(c, 35, 31, 13.5, 9.5, planks("alt", 14, R), opening(planks("alt", 10), 6, 8.25, 5, "alt"), 3.75, 9, tone=L, down="q")
    p, q = hut(c, 31, 44, 11, 9, planks("alt", 11, R), planks("alt", 9), 3.25, 9)
    c.b(p - .25, p + 5.5, q + 9.25, q + 12.5, 0, 6, planks("main", 6, R), planks("main", 4), Wall("main", T))
    torn(c, p, q, [(1.25, 1.25), (2.5, 1.5), (5.5, 2), (6.5, 2.75), (4.5, 3.75), (3.25, 4.25), (3.5, 6.5), (1.75, 7.25), (1, 4.5)], lambda a, b: 3.25 + 5.75 * (a - p) / 11)


def shanty(draw):
    def make(stage):
        if stage:
            return None
        c = House(stage, 32, 44, 47)
        draw(c)
        return c
    return make


SHANTYHOUSES = [shanty(f) for f in (red_huts, three_huts, farmhouse, torn_hut)]
