"""Buildings of the modern airport for shapekit. All measures were read off the unrolled walls of upstream's 1x shapes, times 4."""
import numpy as np
from shapekit import L, MATS, R, T, Cell, Face


def floors(face, n, first=26, pitch=24, high=12, spans=(), step=16, length=400, small=None):
    """Ribbon windows. spans: (u0, u1) on the wall. A lintel in the second colour runs above every row."""
    for k in range(n):
        z = first + pitch * k
        face.rect(0, length, z + high, z + high + 4, "alt")
        face.rect(0, length, z + high + 3, z + high + 4, "alt", T)
        for u0, u1 in (small if small and k == n - 1 else spans):
            face.window(u0, u1, z, z + high, step=step)
    return face


def aircon(c, p, q, z, along="p", n=2):
    """Air conditioning units on a roof, a duct to them: as on upstream's office block."""
    for k in range(n):
        a, b = (p + 14 * k, q) if along == "p" else (p, q + 14 * k)
        c.box(a, a + 9, b, b + 9, z, z + 5, "metal")


def mast(c, p, q, z, high, mat="metal"):
    """An aerial: a foot, a thick lower part, a thin upper part."""
    c.box(p - 1, p + 3, q - 1, q + 3, z, z + 3, mat)
    c.pole(p, q, z, z + high * .6, mat=mat)
    x, y = c.at(p, q)
    c.wall(x, y, x + 2, y, z + high * .6, z + high, mat, R)


def terminal(flip=False):
    c = Cell(42, 91, flip=flip)
    # Main block, 148 by 84.
    left = Face().rect(0, 200, 0, 16, "alt")
    floors(left, 3, spans=((4, 112), (128, 144)), small=((4, 41), (45, 58), (61, 74), (77, 90), (93, 112), (128, 144)))
    left.rect(112, 128, 16, 200, "alt").rect(144, 148, 16, 200, "alt").rect(0, 4, 16, 200, "alt")
    left.joints((40, 76), 16, 26).joints((40, 76), 42, 50).joints((58,), 66, 74)
    left.rect(115, 125, 30, 84, "glass").every(115, 125, 5, 1, 30, 84, "alt")  # the stairs behind glass bricks
    for z in range(38, 84, 8):
        left.rect(115, 125, z, z + 1, "alt", T)
    left.rect(40, 96, 24, 40, "wood").rect(40, 96, 39, 40, "wood", T).every(47, 96, 8, 1, 24, 39, "wood", R)
    left.window(24, 48, 0, 14, step=7).rect(34, 36, 0, 14, "alt")
    right = Face().rect(0, 200, 0, 16, "alt")
    floors(right, 3, spans=((4, 24), (32, 80)))
    right.rect(24, 32, 16, 200, "alt").rect(80, 84, 16, 200, "alt").rect(0, 4, 16, 200, "alt").joints((56,), 16, 26).joints((56,), 42, 50).joints((56,), 66, 74)
    right.window(46, 62, 4, 11, step=8)
    c.box(0, 148, 0, 84, 0, 90, left, right, None)
    c.box(-4, 152, -4, 88, 88, 100, "main", top="roof")
    c.rim(-4, 152, -4, 88, 98, 105)
    # Canopy and entrance.
    c.box(46, 106, -20, 0, 18, 22, "wood")
    c.box(48, 104, -18, 0, 22, 22, None, None, Face("wood").rect(1, 55, 1, 17, "wood", T))
    for p in (50, 98):
        c.pole(p, -18, 0, 18, 4, "main")
    c.box(24, 48, -3, 0, 0, 1, "alt")
    # Penthouse with the sign.
    pl = floors(Face(), 1, 112, spans=((5, 60),))
    pl.rect(0, 5, 0, 200, "alt").rect(60, 64, 0, 200, "alt")
    pr = floors(Face(), 1, 112, spans=((5, 28),), step=11)
    pr.rect(0, 5, 0, 200, "alt").rect(28, 32, 0, 200, "alt")
    c.box(78, 142, 42, 74, 100, 142, pl, pr, "roof")
    c.rim(76, 144, 40, 76, 136, 146)
    c.box(88, 136, 36, 40, 128, 150, Face("wood").rect(0, 48, 149, 150, "wood", T).rect(2, 46, 131, 132, "wood", R).rect(2, 46, 146, 147, "wood", R)
          .rect(2, 3, 131, 147, "wood", R).rect(45, 46, 131, 147, "wood", R))
    aircon(c, 108, 54, 142)
    mast(c, 128, 60, 142, 54)
    mast(c, 120, 60, 142, 42)
    mast(c, 142, 6, 100, 34)
    mast(c, 140, 12, 100, 34)
    # Terrace.
    c.railing(8, 78, 78, 78, 100)
    c.railing(70, 8, 70, 42, 100)
    c.railing(8, 8, 8, 78, 100)
    c.railing(8, 8, 70, 8, 100)
    aircon(c, 92, 14, 100)
    aircon(c, 30, 40, 100, "q", 1)
    return c


def tower():
    """Control tower: a block on posts, a wider floor on top of it, the cab with slanting glass, a radar dish."""
    c = Cell(32, 91)
    # Ground floor under the block.
    gl = floors(Face().rect(0, 99, 0, 12, "alt"), 1, 20, spans=((4, 40),), length=60)
    gl.rect(0, 4, 12, 99, "alt").rect(40, 48, 12, 99, "alt")
    gr = floors(Face().rect(0, 99, 0, 12, "alt"), 1, 20, spans=((4, 26),), length=60).rect(0, 4, 12, 99, "alt")
    c.box(36, 84, 4, 34, 0, 36, gl, gr, None)
    # The block, 80 by 76, from 36 to 132.
    bl = floors(Face().rect(0, 99, 0, 42, "alt"), 3, 54, spans=((4, 76),), length=90)
    bl.rect(0, 4, 42, 122, "alt").rect(76, 80, 36, 200, "alt").joints((40,), 42, 54).joints((40,), 70, 78).joints((40,), 94, 102)
    br = floors(Face().rect(0, 99, 0, 42, "alt"), 3, 54, spans=((4, 72),), length=90)
    br.rect(0, 4, 42, 122, "alt").rect(72, 76, 36, 200, "alt").joints((38,), 42, 54).joints((38,), 70, 78).joints((38,), 94, 102)
    for q in (0, 16, 56, 70):
        c.pole(0, q, 0, 36, 4, "alt")
    c.pole(76, 0, 0, 36, 4, "alt")
    c.box(0, 80, 0, 76, 36, 130, bl, br, "roof")
    c.rim(0, 80, 0, 76, 128, 134)
    # The wide floor, 56 by 120.
    wl = floors(Face(), 1, 124, spans=((4, 52),), length=60).rect(0, 4, 0, 200, "alt").rect(52, 56, 0, 200, "alt")
    wr = Face()
    wr.rect(0, 120, 144, 148, "alt").rect(0, 120, 147, 148, "alt", T)
    for u in range(4, 112, 23):
        wr.window(u, u + 19, 132, 144, step=9)
    wr.rect(0, 3, 0, 200, "alt").rect(117, 120, 0, 200, "alt")
    c.box(28, 84, -4, 116, 116, 148, wl, wr, None)
    c.box(26, 86, -6, 118, 147, 152, "main", top="roof")
    c.rim(26, 86, -6, 118, 150, 157)
    # Cab: glass that leans outwards, in slices of two pixels.
    for k in range(16):
        z, o = 152 + 2 * k, k // 2
        def pane(u, zz, tone, o=o, k=k):
            f = Face("glass")
            for at in ((0, 18, 33) if tone == L else (0, 17, 34, 50)):
                f.rect(at + o - (at == 0) * o, at + o + 3, 0, 999, "main")
            f.rect(0, 200, 152, 155, "main")
            return f(u, zz, tone)
        c.box(40 - o, 76 + o, 40 - o, 93 + o, z, z + 2, pane, pane, None)
    lights = Face("metal").every(8, 52, 16, 8, 187, 197, "wood").rect(0, 99, 200, 202, "metal", T)
    right = Face("metal").every(6, 86, 16, 8, 187, 197, "wood").rect(0, 99, 200, 202, "metal", T)
    c.box(31, 87, 31, 105, 184, 202, lights, right, Face("metal", T))
    c.box(35, 83, 35, 101, 202, 202, None, None, "roof")
    # On the roof: dish on a trestle, aerials, a hatch.
    c.box(60, 72, 48, 60, 202, 206, "metal")
    for p, q in ((62, 50), (70, 50), (62, 58)):
        c.pole(p, q, 206, 222)
    c.railing(62, 50, 72, 50, 206, 14, 10)
    c.railing(62, 50, 62, 60, 206, 14, 10)
    dish(c, *c.at(66, 52), 236)
    mast(c, 44, 48, 202, 42)
    mast(c, 46, 60, 202, 50)
    mast(c, 44, 68, 202, 60)
    aircon(c, 44, 80, 202, "q", 1)
    return c


def dish(c, x, y, z, r=15, squash=.8, side=1):
    """A dish that looks to the left (side 1) or right (-1): a dark bowl with a light edge and three struts to its feed."""
    dx, dy = side * (c.px + .5 - x) + 4, c.py + .5 + z - y
    e = np.hypot(dx / squash, dy + dx * .15) / r
    shape = np.full(e.shape, -1)
    shape[e < 1.0] = 180
    shape[e < .87] = 178
    shape[(e < .87) & (dx + dy > r * .55)] = 179
    back = (np.hypot((dx - 4) / squash, dy + dx * .15) / r < 1) & (e >= 1.0)
    shape[back] = 179
    c._put(shape >= 0, np.float64(z), shape)
    s, k = squash / .8, r / 15
    for ex, ey in ((-6, -9), (-7, 8), (7, 2)):
        c.line([(x + side * (ex * s * k - 4), y + ey * k, z + 1), (x - side * (4 + 7 * s * k), y - 1, z + 1)], "metal", T)
    c.line([(x - side * (4 + 8 * s * k) - 1, y - 1, z + 2), (x - side * (4 + 8 * s * k) + 1, y - 1, z + 2)], "metal", T, 2)


def rotunda():
    """Departure lounge: eight sides on round posts, a drum and a mast on its roof."""
    c = Cell(32, 92)
    base = [(96, 344), (32, 312), (24, 302), (24, 284), (32, 274), (96, 242), (160, 242), (224, 274), (232, 284), (232, 302), (224, 312), (160, 344)]

    def grow(points, d):
        return [(128 + (x - 128) * (1 + d / 104), 293 + (y - 293) * (1 + d / 104)) for x, y in points]

    def side(k):
        (xa, _), (xb, _) = base[k], base[(k + 1) % 12]
        n = abs(xa - xb)
        f = Face().rect(0, 99, 0, 6, "alt")
        if n < 20:
            for j in range(3):
                f.rect(0, 99, 16 + 24 * j, 28 + 24 * j, "glass").rect(0, 99, 28 + 24 * j, 32 + 24 * j, "alt")
            return f.rect(0, 2, 6, 80, "alt")
        floors(f, 3, 16, spans=((4, n - 4),), length=99, step=14)
        return f.rect(0, 4, 6, 80, "alt").rect(n - 4, n, 6, 80, "alt").joints((n // 2,), 6, 16).joints((n // 2,), 32, 40).joints((n // 2,), 56, 64)
    # Posts first: they stand under the building.
    for x, y in ((40, 336), (96, 364), (160, 364), (216, 336)):
        c.disc(x, y - 4, 8, 0, 60, "wood", None, (-.3, .5))
    c.z[c.z > -1e9] = -1e8
    c.prism(base, 0, 84, side, None)
    outer, inner = grow(base, 2), grow(base, -6)
    c.prism(outer, 80, 98, "main", "main")
    # The roof lies a little lower than the edge: its far inner side shows.
    c.polygon(inner, 98, "roof")
    for (xa, ya), (xb, yb) in zip(inner, inner[1:] + inner[:1]):
        if xa < xb:
            c.wall(xa, ya + 5, xb, yb + 5, 98, 102, "main", R if yb < ya else L)
    # Railing: posts all round, two rails.
    ring = grow(base, -12)
    for (xa, ya), (xb, yb) in zip(ring, ring[1:] + ring[:1]):
        a, b = ((xa, ya), (xb, yb)) if xa < xb else ((xb, yb), (xa, ya))
        if abs(a[0] - b[0]) < 2:
            continue
        n = abs(b[0] - a[0])
        f = Face(None).rect(0, 99, 102, 103, "metal").rect(0, 99, 106, 107, "metal", T).every(0, n, 8, 2, 98, 107, "metal")
        c.wall(round(a[0]), a[1], round(b[0]), b[1], 98, 107, f, R if b[1] <= a[1] else L)
    # Drum and mast.
    c.disc(128, 292, 40, 98, 118, Face("wood").rect(-99, 99, 98, 100, "wood", L).every(-60, 60, 10, 1, 100, 116, "wood", L), "main", (-.5, .55))
    c.disc(128, 292, 36, 118, 118, "main", "roof")
    c.disc(128, 292, 7, 118, 122, "wood")
    c.disc(128, 292, 4, 118, 178, "wood", "wood", (-.1, .5))
    return c


def lhall():
    """The L shaped hall: stairs with blue panels in the corner, one wing on posts."""
    c = Cell(25, 86.5)
    top = 114
    fl = floors(Face().rect(0, 99, 0, 12, "alt"), 4, spans=((4, 44),), length=60, step=13)
    fl.rect(0, 4, 12, top, "alt").rect(44, 48, 12, top, "alt")
    stairs = Face("alt")
    for k in range(4):
        z = 26 + 24 * k
        stairs.window(4, 36, z, z + 12, step=11)
        if k:
            stairs.rect(4, 36, z - 10, z, "wood").rect(4, 36, z - 1, z, "wood", T).every(14, 36, 11, 1, z - 10, z - 1, "wood", L)
    stairs.rect(4, 36, 12, 26, "main").window(9, 31, 0, 20, step=10)
    c.box(0, 48, 0, 76, 0, top + 4, fl, stairs, None)
    wl = floors(Face(), 3, 50, spans=((4, 28),), length=60, step=12).rect(0, 4, 0, top, "alt").rect(28, 32, 0, top, "alt")
    wr = floors(Face(), 3, 50, spans=((4, 32),), length=60, step=13).rect(0, 4, 0, top, "alt").rect(32, 36, 0, top, "alt")
    wl.rect(0, 99, 36, 40, "alt")
    wr.rect(0, 99, 36, 40, "alt")
    c.box(-32, 0, 40, 76, 36, top + 4, wl, wr, None)
    for q in (40, 72):
        c.pole(-32, q, 0, 36, 4, "alt")
    # One roof over both arms, with a parapet along the L.
    for a in ((-2, 50, -2, 78), (-34, 0, 38, 78)):
        c.box(*a, top, top + 9, "main", top="roof")
    z0, z1, w = top + 7, top + 14, 4
    c.box(46, 50, -2, 78, z0, z1)
    c.box(-34, 50, 74, 78, z0, z1)
    c.box(-2, 50, -2, 2, z0, z1)
    c.box(-2, 2, -2, 42, z0, z1)
    c.box(-34, 2, 38, 42, z0, z1)
    c.box(-34, -30, 38, 78, z0, z1)
    z = top + 9
    for a in ((6, 70, 42, 70), (42, 6, 42, 70), (6, 6, 42, 6), (6, 6, 6, 46), (-26, 46, 6, 46), (-26, 46, -26, 70), (-26, 70, 6, 70)):
        c.railing(*a, z, 8)
    aircon(c, 18, 26, z)
    aircon(c, -14, 54, z, "q", 1)
    return c


def lowhall():
    """The low L shaped hall of heliports, which stands next to the oil refinery as well."""
    c = Cell(31, 92.5)

    def wall(n, spans, step=13):
        f = Face().window(*spans[0], 12, 26, step=step)
        for s in spans[1:]:
            f.window(*s, 12, 26, step=step)
        return f.rect(0, 200, 26, 30, "alt").rect(0, 200, 29, 30, "alt", T).rect(0, 4, 0, 30, "alt").rect(n - 4, n, 0, 30, "alt")
    c.box(44, 92, 0, 92, 0, 34, wall(48, ((4, 44),)), wall(44, ((4, 40),)), "roof")
    right = wall(44, ((4, 26),), 11).rect(26, 30, 0, 30, "alt").rect(30, 40, 0, 27, "glass").rect(34, 35, 0, 27, "alt").rect(30, 40, 26, 27, "alt", T)
    c.box(0, 48, 44, 92, 0, 34, right, wall(48, ((4, 44),)), "roof")
    z0, z1, w = 31, 40, 4
    c.box(88, 94, -2, 94, z0, z1)
    c.box(-2, 94, 90, 94, z0, z1)
    c.box(42, 94, -2, 2, z0, z1)
    c.box(42, 42 + w, -2, 46, z0, z1)
    c.box(-2, 46, 42, 42 + w, z0, z1)
    c.box(-2, 2, 42, 94, z0, z1)
    aircon(c, 58, 62, 34)
    return c


def lowhall_shell():
    """The same hall without roof and glass: the refinery uses it while it is being built."""
    c = Cell(31, 92.5)

    def wall(n, spans, door=None, inside=False):
        f = Face()
        for a, b in spans:
            f.rect(a, b, 12, 26, None).rect(b - 3, b, 12, 26, "alt", "other").rect(a, b - 1, 12, 14, "main", T)
        f.rect(0, 200, 26, 30, "alt").rect(0, 200, 29, 30, "alt", T).rect(0, 4, 0, 30, "alt").rect(n - 4, n, 0, 30, "alt")
        if inside:
            f.rect(44, 48, 0, 30, "alt")
        if door:
            f.rect(door - 4, door, 0, 30, "alt").rect(door, door + 10, 0, 27, None).rect(door, door + 10, 26, 27, "alt", T)
        return f.rect(0, 200, 38, 40, "main", T)
    c.box(44, 92, 0, 92, 0, 0, None, None, Face("base", T))
    c.box(0, 48, 44, 92, 0, 0, None, None, Face("base", T))
    far = wall(92, ((4, 44), (48, 88)), inside=True)
    c.wall(*c.at(92, 88), *c.at(0, 88), 0, 40, far, L, "back")
    c.wall(*c.at(88, 0), *c.at(88, 92), 0, 40, far, R)
    c.wall(*c.at(92, 0), *c.at(44, 0), 0, 40, wall(48, ((4, 44),)), L, "back")
    c.wall(*c.at(44, 0), *c.at(44, 44), 0, 40, wall(44, ((4, 40),)), R)
    c.wall(*c.at(44, 44), *c.at(0, 44), 0, 40, wall(44, ((4, 26),), 30), L, "back")
    c.wall(*c.at(0, 44), *c.at(0, 92), 0, 40, wall(48, ((4, 44),)), R)
    for box in ((88, 92, 0, 92), (0, 92, 88, 92), (44, 92, 0, 4), (44, 48, 0, 48), (0, 48, 44, 48), (0, 4, 44, 92)):
        c.box(*box, 39, 40)
    return c


def lowhall_pit():
    c = Cell(31, 92.5)
    c.box(44, 92, 0, 92, 0, 0, None, None, Face("base", T))
    return c.box(0, 48, 44, 92, 0, 0, None, None, Face("base", T)) or c


def transmitter():
    """Lattice mast with three dishes and three stays."""
    c = Cell(32, 84)
    n, top = 22, 286
    corners = [(0, 0), (n, 0), (n, n), (0, n)]

    def spot(k, z):
        p, q = corners[k % 4]
        x, y = c.at(p + 1, q + 1)
        return x, y, z
    for k, tone in ((1, L), (2, L), (0, L), (3, R)):  # sides: two far ones first
        for j, z in enumerate(range(0, top, 25)):
            c.line([spot(k, z), spot(k + 1, z)], "metal", tone, 1)
            c.line([spot(k, z), spot(k + 1, z + 25)], "metal", tone)
            c.line([spot(k + 1, z), spot(k, z + 25)], "metal", tone)
    for k, (p, q) in enumerate(corners):
        c.box(p, p + 3, q, q + 3, 0, top + 2, Face("metal", L), Face("metal", R), Face("metal", T))
        c.box(p - 2, p + 5, q - 2, q + 5, 0, 4, "metal")
    c.box(-1, n + 4, -1, n + 4, top, top + 3, "metal")
    c.railing(-1, -1, n + 4, -1, top + 3, 8, 8)
    c.railing(-1, -1, -1, n + 4, top + 3, 8, 8)
    mast(c, 4, 20, top + 3, 34)
    mast(c, 6, 12, top + 3, 24)
    x, y = c.at(0, 0)
    for x0, y0, z0, x1, y1 in ((104, 326, 250, 23, 326), (152, 326, 226, 239, 326), (128, 336, 250, 126, 378)):
        c.line([(x0, y0, z0), (x1, y1, 0)], "metal", T, 1)
        c.line([(x0 + 1, y0, z0), (x1 + 1, y1, 0)], "metal", R, 1)
        c.wall(x1 - 3, y1, x1 + 4, y1, 0, 5, "metal", L)
    dish(c, 112, 346, 300, 23, .5)
    dish(c, 124, 346, 250, 23, .5)
    dish(c, 148, 346, 268, 23, .5, -1)
    return c


# --- Jet bridges and fences ---
def tube(c, length, z0, z1, ribs=8):
    """Corrugated wall of a jet bridge."""
    f = Face("metal", R).rect(0, 999, z1 - 2, z1, "metal", T).rect(0, 999, z0, z0 + 2, "metal", L)
    f.every(0, length, ribs, 2, z0, z1, "metal", T).every(3, length, ribs, 4, z0 + 4, z1 - 5, "metal", L)
    return f


def dark_tube(c, length, z0, z1, ribs=8):
    f = Face("metal", L).rect(0, 999, z1 - 2, z1, "metal", R).every(0, length, ribs, 2, z0, z1, "metal", R)
    return f


def rib_top(axis, ribs=8):
    """Roof of a jet bridge: ribs across it. axis 0: the bridge runs along p, 1: along q."""
    def look(p, q, tone):
        a = q if axis else p
        return np.where(a % ribs < 2, 179, np.where(a % ribs < 3, 178, 180))
    return look


def open_end(width, z0, z1):
    """The end of a bridge: a frame round a dark opening."""
    return Face("metal", R).rect(3, width - 3, z0 + 3, z1 - 3, "metal", L)


def bridge_long():
    """The long covered way to the round lounge."""
    c = Cell(19, 90.5)
    c.box(0, 20, 0, 152, 50, 76, open_end(20, 50, 76), tube(c, 200, 50, 76), rib_top(1))
    for q in (0, 128):
        c.pole(0, q, 0, 50, 4)
        c.pole(16, q, 0, 50, 4)
    return c


def flat_tube(c, x0, x1, y, depth, z0, z1, legs=()):
    """A bridge that runs straight across the screen: front wall and roof."""
    n = x1 - x0
    ground = [(x0, y - depth), (x1, y - depth), (x1, y), (x0, y)]
    c.polygon(ground, z1, lambda x, yy, tone: np.where(x % 8 < 2, 179, np.where(x % 8 < 3, 178, 180)))
    c.wall(x0, y, x1, y, z0, z1, tube(c, n, z0, z1), R)
    c.wall(x0, y, x0 + 4, y, z0, z1, Face("metal", L), L)
    for x in legs:
        c.wall(x, y, x + 2, y, 0, z0, Face("metal", L), L)
        c.wall(x + 2, y, x + 4, y, 0, z0, Face("metal", R), R)


def deep_tube(c, x0, x1, y0, y1, z0, z1, end=True):
    """A bridge that runs up the screen, from the front end at y1 to y0."""
    ground = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    c.polygon(ground, z1, lambda x, yy, tone: np.where(x < x0 + 3, 178, np.where(x > x1 - 3, 180, np.where(yy % 8 < 2, 178, np.where(yy % 8 < 4, 180, 179)))))
    if end:
        c.wall(x0, y1, x1, y1, z0, z1, open_end(x1 - x0, z0, z1), R)
        for x in (x0, x1 - 4):
            c.wall(x, y1, x + 2, y1, 0, z0, Face("metal", L), L)
            c.wall(x + 2, y1, x + 4, y1, 0, z0, Face("metal", R), R)


def bridge_a():
    c = Cell(45, 90)
    deep_tube(c, 152, 172, 308, 342, 16, 40, end=False)
    flat_tube(c, 112, 160, 348, 16, 16, 40, (116,))
    c.box(0, 30, 0, 20, 16, 40, dark_tube(c, 40, 16, 40), open_end(20, 16, 40), rib_top(0))
    c.pole(0, 0, 0, 16, 4)
    c.pole(0, 16, 0, 16, 4)
    return c


def bridge_b():
    c = Cell(44, 76.5)
    flat_tube(c, 120, 170, 308, 16, 16, 40, (124,))
    c.box(0, 20, 0, 24, 16, 40, dark_tube(c, 40, 16, 40), tube(c, 24, 16, 40), rib_top(1))
    c.pole(0, 20, 0, 16, 4)
    deep_tube(c, 160, 180, 296, 324, 16, 40)
    return c


def bridge_c():
    c = Cell(25, 78)
    c.box(0, 36, 0, 20, 16, 40, dark_tube(c, 40, 16, 40), None, rib_top(0))
    c.pole(32, 0, 0, 16, 4)
    flat_tube(c, 108, 160, 312, 16, 16, 40, (152,))
    deep_tube(c, 100, 120, 300, 328, 16, 40)
    return c


def fence(flip=False):
    """Low fence along a tile edge: rail and pickets in the company colour, grey pickets between them."""
    c = Cell(64, 80.5, flip=flip)
    f = Face(None).every(0, 128, 8, 3, 0, 16, "metal").every(0, 128, 16, 3, 0, 16, "wood")
    f.rect(0, 128, 5, 7, "metal").rect(0, 128, 13, 16, "wood").rect(0, 128, 15, 16, "wood", T)
    c.box(0, 128, 0, 2, 0, 16, f, None, Face("wood", T))
    return c


# --- Hangars ---
def sash(face, u, z=8, high=27):
    """A small window: light lintel and sill, thin sides, a cross bar."""
    top = z + high
    face.rect(u, u + 13, z, top, "metal", R).rect(u + 1, u + 12, z + 3, top - 3, "glass").rect(u + 6, u + 7, z + 3, top - 3, "metal", R)
    face.rect(u + 1, u + 12, z + high // 2 + 1, z + high // 2 + 2, "metal", R).rect(u + 1, u + 3, z + 3, top - 3, "glass", L)
    face.rect(u - 1, u + 14, z - 1, z + 2, "metal", T).rect(u, u + 13, top - 3, top, "metal", T)


def arch(q):
    t = abs((min(max(q, 0), 128) - 64) / 64)
    return 78 + 36 * (1 - t ** 2.3) ** .5


def hangar(old=False, closed=False, flip=False):
    c = Cell(32, 64, h=256, flip=flip)
    side = Face("main")
    if old:  # planks with cover strips, small windows
        side.every(5, 128, 8, 1, 0, 68, "main", R).every(20, 128, 24, 3, 0, 68, "main", R).rect(0, 3, 0, 68, "main", R)
        for u in (8, 32, 80):
            sash(side, u)
        back = Face("main").every(5, 128, 8, 1, 0, 68, "main", L).every(20, 128, 24, 3, 0, 68, "main", L)
        front = back if closed else None
        post = "main"
    else:  # three ribbons of windows
        def ribbons():
            f = Face("main")
            for z in (4, 28, 52):
                f.rect(0, 128, z + 12, z + 16, "alt").rect(0, 128, z + 15, z + 16, "alt", T).window(8, 120, z, z + 12, step=14)
            for z in (20, 44):
                f.joints((36, 64, 92), z, z + 8)
            return f.rect(0, 8, 0, 68, "alt").rect(120, 128, 0, 68, "alt")
        side, front, post = ribbons(), ribbons() if closed else None, "alt"
        back = None
    if not closed:  # through the open front we see the inside of the far wall
        c.mark = 2
        inner = Face("main")
        if old:
            inner.every(5, 128, 8, 1, 0, 68, "main", R).every(20, 128, 24, 3, 0, 68, "main", R)
        else:
            for z in (16, 40, 64):
                inner.rect(0, 128, z, z + 4, "alt").rect(0, 128, z + 3, z + 4, "alt", T)
            inner.every(24, 128, 24, 3, 0, 68, "alt")
        c.box(0, 128, 128, 130, 0, 68, inner, None, None)
        c.box(0, 8, 120, 128, 0, 68, post, post, None)
        c.mark = 1
    c.box(0, 128, 0, 128, 0, 68, side, front, None)
    if not closed:
        c.box(0, 8, 0, 8, 0, 68, post, post, None)
    # Gutter, roof, gable.
    c.box(-2, 128, -2, 0, 68, 78, Face("metal").rect(0, 200, 76, 78, "metal", R).rect(0, 200, 68, 69, "metal", R), "metal", Face("metal", T))
    bay = 32 if old else 16

    def roof(p, q, slope):
        rib = p % bay < 4
        out = np.where(rib, np.where(p % bay < 2, MATS["metal"][T if slope < 1.2 else R], MATS["metal"][R if slope < 1.2 else L]), 0)
        if old:
            seam = (p % 8 < 1) | (q % 28 < .9)
            return np.where(rib, out, np.where(seam, MATS["roof"][L], MATS["roof"][R]))
        light = np.where((p % 16 >= 10) & (p % 16 < 11) | (q % 14 < 1), MATS["metal"][R], MATS["glass"][T])
        return np.where(rib, out, np.where(q < 5, MATS["wood"][L], np.where(q < 6.5, MATS["metal"][T], light)))
    c.vault(130, 128, arch, roof)

    def gable(u, z, tone):
        top = np.vectorize(arch)(u)
        if old:
            out = np.where((u % 16 < 1), MATS["wood"][L], MATS["wood"][R])
            out = np.where((np.abs(u - 64) < 14) & (z > 86) & (z < 98), np.where(z.astype(int) % 3 == 0, MATS["wood"][T], MATS["wood"][L]), out)
        else:
            out = np.where(u % 8 < 3, MATS["metal"][R], MATS["wood"][L])
            out = np.where((z >= 90) & (z < 92), MATS["metal"][R], out)
        out = np.where(z > top - 5, MATS["metal"][R], out)
        out = np.where(z > top - 1.5, MATS["metal"][T], out)
        return np.where(z > top, -1, np.where(z < 72, MATS["metal"][R], np.where(z < 73, MATS["metal"][T], out)))
    c.box(0, 0, 0, 128, 68, 118, None, gable, None)
    return c


def hangars(old):
    return {(1, 1): hangar(old), (1, 66): hangar(old, flip=True), (1, 131): hangar(old, True), (1, 196): hangar(old, True, True)}


BUILDINGS = {(1, 1): terminal, (66, 1): tower, (131, 1): rotunda, (196, 1): lhall, (1, 98): lambda: terminal(True),
             (261, 1): bridge_a, (261, 98): bridge_b, (261, 195): bridge_c, (326, 1): bridge_long, (391, 1): fence, (391, 98): lambda: fence(True),
             (456, 1): lowhall, (456, 98): lowhall_shell, (456, 195): lowhall_pit, (521, 1): transmitter}


# --- Old airport: planks, one sheet for three tiles ---
def planks(posts=()):
    f = Face("main").every(5, 400, 8, 1, 0, 200, "main", "other")
    for u in posts:
        f.rect(u, u + 3, 0, 200, "main", "other")
    return f


def hall(c, p0, q0, n, front, side):
    """A low hall whose ridge lies close to its front: 76 deep, eaves at 44 in front and 32 behind."""
    def height(p):
        u = p - p0
        return 44 + .5 * u if u < 20 else 54 - .39 * (u - 20)

    def gable(u, z, tone):
        top = np.vectorize(height)(u + p0)
        out = side(u, z, tone)
        out = np.where(z > top - 5, MATS["main"][T], np.where(z > top - 6, MATS["roof"][L], out))
        return np.where(z > top, -1, out)

    def tiles(p, q):
        """Rows of felt shingles; every other row is moved by half a shingle."""
        u = p - p0
        if 17.5 < u < 21:
            return np.full(q.shape, MATS["roof"][T])
        row = int(np.floor(u / 5))
        body, line = (R, L) if u < 20 else (L, R)
        joint = (q - q0 + 7 * (row % 2)) % 14 < 1.2
        edge = u % 5 < (1 if u < 20 else .7)
        out = np.where(edge | joint, MATS["roof"][line], MATS["roof"][body])
        return np.where((q < q0 - 1) | (q > q0 + n + 1), MATS["roof"][R], out)
    c.box(p0, p0 + 76, q0, q0 + n, 0, 44, None, front, None)
    c.wall(*c.at(p0 + 76, q0), *c.at(p0, q0), 0, 70, gable, L, "back")
    c.box(p0 - 3, p0 - 3, q0 - 3, q0 + n + 3, 39, 43, None, Face("roof", T).rect(0, 400, 39, 40, "roof", L), None)
    c.ridged(p0 - 3, p0 + 78, q0 - 3, q0 + n + 3, height, tiles)


def door(face, u0, u1, z=37):
    """A plank door in a deep frame."""
    face.rect(u0, u1, 0, z, "main", L).rect(u0, u1, z - 3, z, "main", T).rect(u0 + 2, u0 + 3, 0, z - 3, "main", R).every(u0 + 7, u1 - 2, 5, 1, 0, z - 5, "roof", L)
    face.rect(u1 - 5, u1 - 3, 15, 17, "metal", T)


def oldairport():
    c = Cell(32, 96.75, w=512, h=387)
    front = planks((20, 28, 52, 68, 92))
    for u in (7, 55, 78):
        sash(front, u)
    door(front, 31, 49)
    hall(c, 22, 50, 118, front, planks((20, 48)))
    front = planks((24, 104))
    for u in (10, 97):
        sash(front, u)
    hall(c, 24, 200, 120, front, planks((20, 48)))
    # The tower stands in the second hall, a little before its wall, and so cuts through its eaves.
    p0, q0 = 20, 232
    left, right = planks((18,)), planks((20, 36))
    sash(right, 5)
    door(right, 37, 53)
    for f, n in ((left, 36), (right, 56)):
        f.rect(0, n, 96, 99, "main", T).rect(0, n, 116, 120, "main", L).rect(0, 2, 0, 120, "main", T).rect(n - 2, n, 0, 120, "main", "other")
    for f, spans in ((left, ((4, 16), (20, 32))), (right, ((4, 21), (24, 37), (40, 52)))):
        for u0, u1 in spans:
            f.rect(u0 - 1, u1 + 1, 99, 117, "main", T).window(u0, u1, 100, 116, "main", step=9)
    c.box(p0, p0 + 36, q0, q0 + 56, 0, 122, left, right, None)
    bands = Face("main").rect(0, 99, 80, 84, "metal", T).rect(0, 99, 88, 92, "metal", T).rect(0, 99, 80, 81, "metal", L).rect(0, 99, 88, 89, "metal", L)
    c.box(p0 - 3, p0 + 38, q0 - 3, q0 + 58, 80, 93, bands, bands, "main")
    c.box(p0 - 3, p0 + 38, q0 - 3, q0 + 58, 120, 126, Face("roof", L).rect(0, 99, 124, 126, "roof", R), Face("roof", R).rect(0, 99, 124, 126, "roof", T), "roof")
    for u0, u1 in ((13, 32), (35, 53)):
        board = Face("wood", R).rect(0, 99, 77, 79, "wood", T).rect(0, 99, 58, 59, "wood", L).rect(2, u1 - u0 - 2, 67, 69, "metal", T).rect(4, u1 - u0 - 5, 63, 64, "metal", T)
        c.box(p0 - 3, p0, q0 + u0, q0 + u1, 58, 79, "wood", board, "wood")
    for p, q, high in ((22, 6, 22), (18, 12, 24), (6, 32, 34), (6, 44, 36)):
        mast(c, p0 + p, q0 + q, 126, high, "alt")
    watertower(c, 466, 212)
    return c


def watertower(c, x, y, r=30):
    """A tank on six legs, chequered in the company colour and white."""
    def checks(u, z, tone):
        blue = (np.floor((u + 60) / 20) + np.floor((z - 62) / 17)) % 2 == 0
        return np.where(blue, MATS["wood"][min(tone, R)], MATS["metal"][T if tone == T else tone])
    legs = [(x + 26 * np.cos(np.radians(a)), y + 13 * np.sin(np.radians(a))) for a in range(15, 375, 60)]
    for z in (20, 42):
        for (xa, ya), (xb, yb) in zip(legs, legs[1:] + legs[:1]):
            c.line([(xa, ya, z), (xb, yb, z)], "main", R if ya + yb > 2 * y else L, 1)
            c.line([(xa, ya, z + 1), (xb, yb, z + 1)], "main", T if ya + yb > 2 * y else L, 1)
    for a, b in legs:
        a, b = round(a) - 1, round(b)
        c.wall(a, b, a + 1, b, 0, 64, "main", L)
        c.wall(a + 1, b, a + 3, b, 0, 64, "main", R)
    c.disc(x, y, r, 62, 112, checks, None, (-9, None))
    c.disc(x, y, r, 111, 113, Face("wood", T), "wood")


def oldairport_base():
    """Yard of the old airport: a strip of bare soil behind, gravel, tarmac at both ends, a picket fence with two gates."""
    c = Cell(32, 96.75, w=512, h=387)
    ground = np.full(c.code.shape, -1)
    s, t = c.px + .5 - 128, 2 * (387 - (c.py + .5))
    p, q = (t - s) / 2, (t + s) / 2
    for k in range(3):
        ground[tile_mask(c, 128 * k, 260 - 64 * k)] = 8
    seen = ground > 0
    wave = 3 * np.sin(q / 17) + 2 * np.sin(q / 7.3 + 1)
    ground[seen & (q < 20) | seen & (q > 308) & (p < 96)] = 3
    ground[seen & (p > 96 + wave) & (q > 18) | seen & (q > 380) | seen & (q > 308) & (p < 5 + wave)] = 107
    c._put(ground > 0, np.zeros(1), ground)

    def pickets(n):
        f = Face(None).rect(0, n, 3, 5, "fence", "other").rect(0, n, 8, 10, "fence", "other").every(0, n - 2, 7, 3, 0, 12, "fence")
        return f.every(0, n - 2, 7, 3, 11, 12, "fence", T)
    for a, b in ((20, 80), (104, 270), (290, 308)):
        c.box(1, 1, a, b, 0, 12, None, pickets(b - a), None)
    c.box(1, 122, 20, 20, 0, 12, pickets(121), None, None)
    c.box(1, 40, 308, 308, 0, 12, pickets(39), None, None)
    return c


def tile_mask(c, x, y):
    """Upstream's flat tile at 4x: 127 rows, x and y of its upper left corner."""
    k = c.py - y
    return (k >= 0) & (k < 127) & (np.abs(c.px + .5 - x - 128) < 2 + 2 * np.minimum(k, 126 - k))


# --- Heliport ---
def heliport():
    """An office block with a round pad on a ring of posts, and a lower wing on legs."""
    c = Cell(35, 91.5, h=387)
    right = floors(Face().rect(0, 200, 0, 16, "alt"), 6, spans=((8, 48), (56, 96)), step=13)
    right.rect(0, 8, 0, 168, "alt").rect(48, 56, 0, 168, "alt").rect(96, 100, 0, 168, "alt")
    left = floors(Face().rect(0, 200, 0, 16, "alt"), 6, spans=((4, 36), (48, 84)), step=12)
    left.rect(0, 4, 0, 168, "alt").rect(36, 48, 0, 168, "alt").rect(84, 92, 0, 168, "alt")
    for k in range(6):
        right.joints((28, 76), 18 + 24 * k, 26 + 24 * k)
        left.joints((20, 66), 18 + 24 * k, 26 + 24 * k)
    c.box(0, 92, 0, 100, 0, 170, left, right, None)
    # Wing on legs.
    for p in (0, 44, 88):
        c.pole(p, -24, 0, 42, 4, "alt")
    wl = floors(Face(), 2, 50, spans=((4, 36), (48, 84)), step=12).rect(0, 200, 0, 42, "alt")
    wl.rect(0, 4, 0, 99, "alt").rect(36, 48, 0, 99, "alt").rect(84, 92, 0, 99, "alt")
    wr = floors(Face(), 2, 50, spans=((4, 20),), step=16).rect(0, 200, 0, 42, "alt").rect(0, 4, 0, 99, "alt").rect(20, 24, 0, 99, "alt")
    c.box(0, 92, -24, 0, 40, 94, wl, wr, Face("roof", R))
    c.rim(-2, 94, -26, 0, 90, 97, 3)
    # Cornice with dark lines, roof.
    lines = Face().rect(0, 200, 173, 176, "metal").rect(0, 200, 180, 183, "metal")
    c.box(-4, 96, -4, 104, 169, 188, lines, lines, "roof")
    c.rim(-4, 96, -4, 104, 186, 193)
    # Ring of posts with braces, and the pad.
    x, y, ring = 148, c.fy - 48, []
    for a in range(0, 360, 20):
        ring.append((x + 64 * np.cos(np.radians(a)), y + 32 * np.sin(np.radians(a))))
    for k, ((xa, ya), (xb, yb)) in enumerate(zip(ring, ring[1:] + ring[:1])):
        c.line([(xa, ya, 188), (xb, yb, 226)], "metal", R)
        c.line([(xa, ya, 226), (xb, yb, 188)], "metal", R)
        a = round(xa)
        c.wall(a - 2, round(ya), a, round(ya), 188, 228, "metal", L)
        c.wall(a, round(ya), a + 2, round(ya), 188, 228, "metal", R)

    def top(px, py, tone):
        d = np.hypot((px + .5 - x) / 80, (py + .5 + 244 - y) / 40)
        return np.where(d > .965, MATS["wood"][T], MATS["roof"][T])
    c.disc(x, y, 80, 226, 244, Face("wood").rect(-400, 400, 226, 228, "wood", L).rect(-400, 400, 242, 244, "wood", T), top, (-9, None))
    return c


def heliport_base():
    c = Cell(32, 96.75, h=387)
    c._put(tile_mask(c, 0, 260), np.zeros(1), np.full(c.code.shape, 8))
    return c
