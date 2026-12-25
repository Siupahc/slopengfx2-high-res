"""Company headquarters, two by two tiles. p and q run from the front corner of the lot; units are pixels of the 1x sprite."""
import numpy as np
from housekit import L, MATS, R, T, House, Wall

BLUES = [(20, 52, 124), (28, 68, 140), (40, 92, 164), (56, 120, 188), (72, 152, 216)]  # company colour


def flag(c, x, y0, y1):
    """A pole with the company flag. x, y0 (top), y1 (foot) on the picture."""
    a = int(x * 4)
    c.over[int(y0 * 4):int(y1 * 4), a + 1:a + 3] = (200, 200, 200, 255)
    c.over[int(y0 * 4):int(y1 * 4), a] = (116, 116, 116, 255)
    c.over[int(y0 * 4) - 3:int(y0 * 4), a:a + 3] = (232, 232, 232, 255)
    for k in range(18):
        # The cloth hangs in folds.
        top = y0 * 4 + 2 + k * 1.25 + 1.5 * np.sin(k * .55)
        for i in range(24):
            shade = 2 + 1.7 * np.sin(k * .75 + i * .12) + (.6 if i < 2 else 0)
            c.over[int(top + i), a + 3 + k] = (*BLUES[int(np.clip(shade, 0, 4))], 255)


def garden_wall(c, along, at, a, b, high, mat, cap=.75):
    """A wall one pixel thick with a coping."""
    f = Wall(mat).r(0, 99, high - cap, high - .25, mat, "other").r(0, 99, high - .25, high, mat, T).r(0, 99, high - cap - .25, high - cap, mat, L)
    f.r(0, 99, 0, .25, mat, L)
    v = (a, b, at, at + 1) if along == "p" else (at, at + 1, a, b)
    c.b(*v, 0, high, f, "same", Wall(mat, T))


def gatepost(c, p, q, high, mat):
    c.b(p, p + 2, q, q + 2, 0, high, Wall(mat).r(.5, 1.5, 1, high - 1.5, mat, "other").r(.75, 1.5, 1, high - 1.75, mat), "same", None)
    c.b(p - .25, p + 2.25, q - .25, q + 2.25, high - .75, high, mat, "same", Wall(mat, T))
    c.b(p + .5, p + 1.5, q + .5, q + 1.5, high, high + .75, mat, "same", Wall(mat, T))


def hut(c, far):
    """A site hut: two windows, a door, one more window."""
    wall = Wall("alt").e(0, 30, 2, .25, 0, 8, "alt", L)
    for u in (2, 8, 18):
        wall.win(u, u + 3, 2.75, 7, 2, 2, border=True)
    wall.r(13, 16.75, 0, 7, "alt", L).r(13.25, 16, 0, 6.75, "wood").r(13.75, 15.5, 4, 6, "glass").r(13.75, 15.5, 1, 3.25, "wood", L).r(13.25, 16, 6.5, 6.75, "wood", T).r(15.25, 15.5, 3.4, 3.75, "metal", T)
    side = Wall("alt").e(0, 30, 2, .25, 0, 12, "alt", R)

    def gable(u, z, tone):
        out = side(u, z, tone)
        top = 8 + 2.5 * np.where(u / 4 < 5.5, u / 4 / 5.5, (10 - u / 4) / 4.5)
        out[z / 4 > top] = -1
        return out
    c.b(29, 39, 31, 53, 0, 8, None, wall, None)
    c.wall(*c.at(39 * 4, 31 * 4), *c.at(29 * 4, 31 * 4), 0, 44, gable, L, "back")

    def roof(p, q):
        front = p < 34.5
        out = np.where(front, MATS["roof"][R], MATS[far][L])
        out[((q - 30.5) % 3.75 < .3)] = MATS["roof"][T]
        out[~front & ((q - 30.5) % 3.75 < .3)] = MATS[far][R]
        out[np.abs(p - 34.5) < .3] = MATS["roof"][T]
        out[(q < 30.9) | (p < 28.8)] = MATS["roof"][L]
        return out
    c.surface(28.5, 39.5, 30.5, 53.5, lambda p, q: 8 + 2.5 * np.where(p < 34.5, (p - 29) / 5.5, (39 - p) / 4.5) + .25, roof)
    c.b(36, 37, 46, 47, 9, 12.5, "metal")
    c.b(27.5, 29, 43.5, 47.5, 0, .75, "alt", "same", Wall("alt", T))


def shed(c, p, q, wide, deep, front, back, doors=0):
    """A lean-to with a metal roof; `doors`: garage doors in its long wall."""
    wall = Wall("alt").e(0, 40, 2, .25, 0, 9, "alt", L)
    for k in range(doors):
        u = 1 + k * (deep - 1) / doors
        wall.r(u, u + 5.25, 0, front - .5, "alt", L).r(u + .25, u + 5, 0, front - .75, "metal")
        for z in np.arange(.75, front - 1, .75):
            wall.r(u + .25, u + 5, z, z + .25, "metal", L)

    def side(u, z, tone):
        out = Wall("alt").e(0, 30, 2, .25, 0, 12, "alt", R)(u, z, tone)
        out[z / 4 > front + (back - front) * u / 4 / wide] = -1
        return out
    c.b(p, p + wide, q, q + deep, 0, front, None, wall, None)
    c.wall(*c.at((p + wide) * 4, q * 4), *c.at(p * 4, q * 4), 0, int(back * 4), side, L, "back")

    def roof(a, b):
        out = np.full(a.shape, MATS["metal"][R])
        out[(b - q) % 1.5 < .3] = MATS["metal"][L]
        out[a < p - .2] = MATS["metal"][T]
        return out
    c.surface(p - .5, p + wide + .25, q - .5, q + deep + .5, lambda a, b: front + (back - front) * (a - p) / wide + .25, roof)


def hq_hut(stage):
    c = House(0, 64, 107, 107.75, 128)
    hut(c, "wood")
    return c


def hq_yard(stage):
    """The hut with a shed and a fence."""
    c = House(0, 64, 107, 107.75, 128)

    def fence(p0, q0, p1, q1):
        n = abs(p1 - p0) + abs(q1 - q0)

        def mesh(u, z, tone):
            out = np.full(u.shape, -1)
            weave = ((u + z) % 5 == 0) | ((u - z) % 5 == 0)
            out[weave] = MATS["wood"][tone]
            out[(z >= 18) | (z < 3) & (z > 0)] = MATS["wood"][T if tone == R else R]
            out[(u % 32 < 3)] = MATS["wood"][L if tone == R else L]
            out[(u % 32 == 2)] = MATS["wood"][R]
            out[u >= n * 4 - 2] = MATS["wood"][L]
            return out
        if p0 == p1:
            c.wall(*c.at(p0 * 4, q0 * 4), *c.at(p0 * 4, q1 * 4), 0, 20, mesh, R)
        else:
            c.wall(*c.at(p1 * 4, q0 * 4), *c.at(p0 * 4, q0 * 4), 0, 20, mesh, L, "back")
    fence(52, 6, 52, 54)
    fence(12, 54, 52, 54)
    hut(c, "roof")
    shed(c, 43.5, 8.5, 6, 16, 5, 7.5, 2)
    fence(12, 6, 52, 6)
    fence(12, 6, 12, 38)
    return c


def hq_bungalow(stage):
    """An office of one storey in the shape of an L, two garages, a low wall round the lot."""
    c = House(0, 64, 107, 107.75, 128)
    garden_wall(c, "p", 63, 0, 31, 2.75, "alt")
    garden_wall(c, "q", 63, 0, 1, 2.75, "alt")

    def face(spots, door=None):
        f = Wall("alt").r(0, 30, 0, .75, "alt", "other")
        for u in spots:
            f.win(u, u + 4, 2, 7.25, 2, 2, border=True, deep=.75, wide=.25)
        if door is not None:
            f.r(door - .5, door + 4, 0, 7.25, "alt", "other").r(door, door + 3.25, 0, 7, "wood").r(door + .5, door + 1.5, 1, 6.25, "glass").r(door + 1.75, door + 2.75, 1, 6.25, "glass")
        return f
    c.b(45, 57, 31, 55, 0, 8.5, face((1, 7)), face((1, 6.75)), None)
    c.b(33, 57, 43, 55, 0, 8.5, face((1.25,), 6.5), face((1, 7)), None)
    c.floor(45, 57, 31, 55, 8, "roof").floor(33, 57, 43, 55, 8, "roof")
    for v in ((45, 57, 31, 32), (45, 46, 31, 43.75), (33, 46, 43, 44), (33, 34, 43, 55), (33, 57, 54, 55), (56, 57, 31, 55)):
        c.b(*v, 7.75, 9, "alt", "same", Wall("wood", T))
    c.aircon(49, 36, 8, 1)
    c.aircon(40, 47, 8, 2)
    c.b(50, 53, 47, 50, 8, 9.25, "alt", "same", "glass")
    c.b(39, 43, 41, 43, 0, .75, "alt", "same", Wall("alt", T))
    shed(c, 50.5, 3.5, 6, 20, 4.5, 7, 2)
    shed(c, 40.5, 3.5, 6, 20, 4, 6.5, 3)
    garden_wall(c, "p", 0, 0, 64, 2.75, "alt")
    garden_wall(c, "q", 0, 0, 38, 2.75, "alt")
    garden_wall(c, "q", 0, 56, 64, 2.75, "alt")
    flag(c, 83.25, 63.75, 84)
    return c


def hq_offices(stage):
    """Two storeys between brick piers, a canopy over the door."""
    c = House(0, 64, 107, 107.75, 128)
    garden_wall(c, "q", 63, 0, 64, 6, "alt")
    garden_wall(c, "p", 63, 0, 64, 6, "alt")
    f = Wall("alt").r(0, 60, 0, 1, "alt", "other")
    for k in range(8):
        u = 4 * k
        if k < 7:
            for z in (0, 10.5):
                f.r(u + 1, u + 4, z + 8.75, z + 9.25, "alt", T).r(u + 1, u + 4, z + 8.5, z + 8.75, "alt", "other")
                f.win(u + 1.25, u + 3.75, z + 2.5, z + 7.75, 2, 3, border=True, deep=.75)
                f.r(u + 1.25, u + 3.75, z + 1, z + 1.75, "alt", L if k % 2 else R)
        f.r(u, u + 1, 0, 22, "main").r(u, u + .25, 0, 22, "main", "other")
    f.r(0, 60, 22, 22.5, "alt", "other").r(0, 60, 24, 24.25, "alt", L)
    door = Wall("alt")
    door.ops = list(f.ops)
    door.r(5, 13, 0, 7.75, "main").r(5.5, 12.5, 0, 7.25, "wood", L)
    for k in range(4):
        door.glass(5.75 + 1.75 * k, 7.25 + 1.75 * k, .25, 7, 1, 2)
    c.b(27, 56, 33, 62, 0, 26, f, door, None)
    c.floor(27, 56, 33, 62, 24.75, "roof")
    c.rim_(27, 56, 33, 62, 24.5, 26, 2.5)
    c.rim_(26.5, 56.5, 32.5, 62.5, 25.25, 26, .75, "alt", "LRlr")
    c.b(33, 45, 40, 48, 24.75, 27.5, Wall("alt").r(2, 10, 25.5, 26.75, "metal", L), Wall("alt").r(1.5, 3.5, 24, 27, "wood"), None)
    c.floor(33, 45, 40, 48, 27, "roof")
    c.rim_(33, 45, 40, 48, 26.75, 27.75, .75)
    for p, q in ((37, 44), (39, 46), (41, 44.5), (35, 46.5)):
        c.mast(p, q, 27, 36, "wood")
    c.aircon(49, 38, 24.75, 1)
    c.aircon(49, 52, 24.75, 2, "q")
    for p, q in ((21.25, 33.75), (25.5, 33.75), (21.25, 46), (25.5, 46)):
        c.b(p, p + 1, q, q + 1, 0, 8.25, "wood", "same", None)
    c.b(21, 27, 33.5, 47.5, 8, 9, "wood", "same", "roof")
    c.rim_(21, 27, 33.5, 47.5, 9, 9.25, .5, "wood", "LRl")
    c.b(22, 27, 34, 47, 0, .75, "alt", "same", Wall("alt", T))
    garden_wall(c, "p", 0, 2, 64, 6, "alt")
    garden_wall(c, "q", 0, 29, 64, 6, "alt")
    gatepost(c, 0, -.0, 9.5, "alt")
    gatepost(c, 0, 27, 9.5, "alt")
    flag(c, 32.25, 48.75, 73)
    return c


def hq_tower(stage):
    """Four storeys of glass between iron piers, a long canopy, a walled front garden."""
    c = House(0, 64, 107, 107.75, 128)
    garden_wall(c, "q", 62.5, 0, 24, 7, "main")
    garden_wall(c, "p", 62.5, 0, 46, 7, "main")
    f = Wall("alt")
    for k in range(4):
        z = 41 - 11 * k
        f.r(0, 60, z, z + 6, "glass").r(0, 60, z - 5, z - 4, "main").r(0, 60, z - 4.25, z - 4, "main", T).r(0, 60, z - .75, z, "wood").r(0, 60, z - .25, z, "wood", T)
        f.e(2, 40, 2, .5, z, z + 6, "wood").r(0, 60, z + 5.75, z + 6, "wood", L).r(0, 60, z + 4.25, z + 4.5, "wood")
    right = Wall()
    right.ops = list(f.ops)
    right.r(0, 60, 1.25, 12, "glass").e(3, 40, 3, .5, 1, 12, "wood").r(0, 60, 9, 9.5, "wood").r(0, 60, 1.25, 1.75, "wood", T)
    right.r(13, 13.25, 1.25, 9, "wood", T).r(16.25, 16.5, 1.25, 9, "wood", T).r(14.5, 15, 1.25, 9, "wood", L).r(14, 14.25, 4, 6, "metal", T).r(15.25, 15.5, 4, 6, "metal", T)
    f.r(0, 60, 0, 3, "alt").r(0, 60, 0, .75, "alt", "other")
    for g in (f, right):
        for u in range(0, 40, 6):
            g.r(u, u + 1, 0, 47, "metal").r(u + .75, u + 1, 0, 47, "metal", "other")
        g.r(0, 60, 47, 50, "main").r(0, 60, 47, 47.25, "main", L)
    c.b(35, 60.5, 17, 53, 0, 50, f, right, None)
    c.floor(35, 60.5, 17, 53, 49, "roof")
    c.rim_(35, 60.5, 17, 53, 48.75, 50, 1, "main")
    c.b(48, 56, 38, 48, 49, 52.5, Wall("alt").r(1, 7, 50, 51.5, "metal", L), Wall("alt").r(2, 4.25, 0, 51.75, "wood").r(6, 8.5, 50, 51.5, "metal", L), "roof")
    c.mast(52, 44, 52.5, 57)
    c.aircon(42, 24, 49, 3, "q")
    c.aircon(50, 26, 49, 2)
    c.b(40, 43, 40, 44, 49, 49.75, "metal", "same", "glass")
    for k in range(3):
        c.b(29 + k * 1.5, 35, 17 - k * .5 + 1, 53, k * .5, k * .5 + .5, "main", "same", Wall("main", T))
    c.b(29, 35, 17, 53.5, 12.5, 14, "metal", "same", "roof")
    c.rim_(29, 35, 17, 53.5, 13.75, 14.25, .5, "metal", "LRl")
    for k in range(7):  # flag poles without flags along the canopy
        c.b(31.5, 32, 22 + 4.25 * k, 22.75 + 4.25 * k, 14, 18.5, "wood")
    garden_wall(c, "q", 0, 44, 64, 7, "main")
    gatepost(c, 0, 62, 10, "main")
    gatepost(c, 0, 42, 10, "main")
    gatepost(c, 62, 0, 10, "main")
    garden_wall(c, "p", 0, 2, 25, 7, "main")
    garden_wall(c, "q", 0, 2, 29, 7, "main")
    gatepost(c, 24, 0, 11, "main")
    gatepost(c, 0, 0, 10, "main")
    gatepost(c, 0, 28.5, 11, "main")
    flag(c, 83.25, 51.75, 81)
    return c


HQS = [hq_hut, hq_yard, hq_bungalow, hq_offices, hq_tower]
