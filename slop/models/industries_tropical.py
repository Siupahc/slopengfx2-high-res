"""Industries of the tropical climate. Units are pixels of the 1x sprite."""
import numpy as np
from housekit import L, MATS, R, T, House, Wall, px  # noqa: F401
from industries_arctic import door, head_frame, head_ropes, head_wheel, sloped, sloped_to  # noqa: F401
from industries_temperate import slopes, trusses  # noqa: F401
from workskit import Shed, Works, boards, grille, hump_face, humps, melt, pylon, ribs, soft  # noqa: F401


# --- copper ore mine ---
def head_house(turn):
    """The shaft: a house from whose roof the winding frame rises."""
    def make(stage):
        if stage and turn:
            return None
        c = Works(stage, 31, 60, 74.75)
        gable, small = [(0, 0), (9.5, 6), (14, 2.5)], [(0, 0), (3.75, 3.75), (7.25, 0)]
        if stage:
            c.floor(0, 14, -2, 11).floor(-6, 0, 2, 9.25)
        lattice = dict(bars=(21,), stays=((11, 20), (22.5, 30)), H=35.75)
        P, Q = 1.25, 1.25
        head_frame(c, 8.5, 0, **lattice)
        for z in (21,):
            c.b(P, P + 1.5, Q, 9, z, z + 1, "metal").b(P + 7, P + 8.5, Q, 9, z, z + 1, "metal")
        for a, b in ((11, 20), (22.5, 30)):
            c.pipe([(P + 1, 2.5, a), (P + 1, 8.5, b)], .7)
        head_frame(c, Q, 0, **lattice)
        if stage == 2:
            return c
        left, right = Wall("alt").r(0, 99, 0, .5, "alt", "other"), Wall("alt").r(0, 99, 0, .5, "alt", "other")
        front = door(Wall("alt").r(0, 99, 0, .5, "alt", "other"), 2.5, 4.75, 4)
        if stage:
            c.shell(0, 14, -2, 11.5, 11.5, left, right, gl=gable, inner=(left, right), floor=False)
            front = Wall("alt").r(2.5, 4.75, 0, 4, "base").r(4.75, 5.5, 0, 4, "alt", "other").r(0, 99, 0, .25, "alt", "other")
            return c.shell(-6, 0, 2, 9.25, 7, left, front, gr=small, inner=(left, left), floor=False)
        c.b(0, 14, -2, -1.75, 0, 19, sloped_to(left, gable, 11.5), None, None).b(0, .25, -2, 11.5, 0, 11.5, None, right, None)
        slopes(c, [(-.8, 11), (9.5, 17.75), (14.8, 13.75)], -2.6, 12, "q", tiles=2)
        c.b(-6, 0, 2, 2.25, 0, 7, left, None, None).b(-6, -5.75, 2, 9.25, 0, 11, None, sloped_to(front, small, 7), None)
        slopes(c, [(1.3, 6.6), (5.75, 11), (9.9, 6.8)], -6.6, .2, "p", tiles=2)
        # Above the roof the near frame stands before the wheel.
        head_wheel(c, turn)
        head_frame(c, Q, 21, (21,), ((22.5, 30),), H=35.75)
        return head_ropes(c, turn)
    return make


def concentrator(stage):
    """A tall block with three stacks behind a long sloping roof."""
    c = Works(stage, 25, 62.5, 74.75)
    if stage == 2:
        return c.floor(0, 14, 0, 18)
    left, right = Wall("alt").r(0, 99, 0, .5, "alt", "other"), Wall("alt").r(0, 99, 0, .5, "alt", "other")
    for u in (2, 6, 10):
        for z in (4, 7.5):
            left.win(u, u + 1.75, z, z + 2, 1, 1, "pale", False, deep=.5, sill=.5, wide=.25)
    left.r(6, 9, 0, 3.5, "alt", T).r(6.25, 8.25, 0, 3.25, "metal").r(8.25, 9, 0, 3.25, "alt", "other").r(7.25, 7.5, 0, 3.25, "metal", L)
    for u, rows in ((3, (2,)), (7, (2, 8)), (11, (2, 8, 14)), (15, (2, 8, 14))):
        for z in rows:
            right.win(u, u + 2, z, z + 4.75, 1, 2, "pale", True, deep=.75, sill=.75, wide=.25)
    profile = [(0, 0), (10.75, 5), (10.76, 9), (18, 9)]
    if stage:
        c.floor(0, 14, 0, 18)
        c.b(13.75, 14, 0, 18, 0, 22, None, sloped_to(right, profile, 12.5), None)
        c.b(0, 14, 17.75, 18, 0, 21.5, Wall("alt").r(0, 99, 20.75, 21.5, "alt", T), None, None)
        return c.shell(0, 14, 0, 18, 12.5, left, right, gr=profile, inner=(Wall("alt"), right), floor=False)
    c.b(0, 14, 0, .25, 0, 12.5, left, None, None).b(0, .25, 0, 18, 0, 22, None, sloped_to(right, profile, 12.5), None)
    slopes(c, [(-.6, 12.25), (10.75, 17.75)], -.6, 14.4, "p", tiles=2)
    c.b(0, 14, 10.5, 10.75, 16, 21, Wall("alt").r(0, 99, 20, 20.25, "alt", "other"), None, None)
    m = MATS["roof"]

    def cover(p, q):
        out = np.full(p.shape, m[T])
        out[q > 14.4] = m[R]
        out[np.abs(q - 14.4) < .2] = m[T]
        out[(p < -.2) | (p > 14.2)] = m[R]
        return out
    c.surface(-.6, 14.6, 10.2, 18.6, lambda p, q: 22.4 - np.abs(q - 14.4) * .3, cover)
    c.b(-.6, 14.6, 10.15, 10.2, 20.4, 21.2, Wall("roof", L), None, None).b(-.65, -.6, 10.2, 18.6, 20.2, 21, None, Wall("roof", R), None)
    c.layer()
    for x, y, top in ((28, 31, 15.2), (31.5, 33, 17.2), (35.5, 34.8, 19.2)):
        p, q = c.on(x, y - 1.4)
        h = y - 2.8 - top
        f = Wall("alt").r(-99, 99, h - 1, h, "alt", T).r(-99, 99, h - 1.25, h - 1, "alt", L).r(-99, 99, 6, 6.25, "alt", L).r(-99, 99, 0, .75, "alt", T)
        c.layer().round(p, q, 2.8, 0, h, f, None, ramp=(-.3, .35)).ring(p, q, 2.8, h, "alt", T, .55).hole(p, q, 2.25, h, "alt", L)
    return c


def crusher(stage):
    """A shed with a wide gate."""
    c = Works(stage, 34, 64, 74.75)
    if stage == 2:
        return c.floor(0, 15, 0, 13)
    left, right = Wall("alt").r(0, 99, 0, .5, "alt", "other"), Wall("alt").r(0, 99, 0, .5, "alt", "other")
    left.r(1.75, 13, 0, 7.5, "alt", T).r(2, 12, 0, 7, "base" if stage else "metal").r(12, 13, 0, 7, "alt", R)
    if not stage:
        left.e(3, 12, 1, .25, 0, 7, "metal", R).r(2, 12, 6.5, 7, "metal", R).r(2, 12, 3.5, 3.75, "metal", R)
    right.r(1.5, 12.5, 6.25, 6.75, "alt", T).r(1.5, 12.5, 6, 6.25, "alt", "other")
    for k in range(5):
        right.win(2 + 2 * k, 3.75 + 2 * k, 6.75, 12.5, 1, 3, "pale", False, deep=.5)
    gable = [(0, 0), (10.75, 6), (15, 2)]
    if stage:
        c.floor(0, 15, 0, 13)
        return c.shell(0, 15, 0, 13, 14, left, right, gl=gable, inner=(Wall("alt"), right), floor=False)
    c.b(0, 15, 0, .25, 0, 21, sloped_to(left, gable, 14), None, None).b(0, .25, 0, 13, 0, 14, None, right, None)
    return slopes(c, [(-.8, 13.5), (10.75, 20.25), (15.7, 15.5)], -.6, 13.6, "q", tiles=2)


def barracks(stage):
    """Two long low sheds."""
    c = Works(stage, 33, 67.25, 74.75)
    if stage == 2:
        return c.floor(0, 24, 0, 8).floor(0, 24, 14.25, 22.25)
    for q0 in (14, 0):
        side = Wall("alt").r(0, 99, 0, .25, "alt", "other")
        end = Wall("alt").r(0, 99, 0, .25, "alt", "other")
        for f, us in ((side, (2, 10, 20)), (end, (2,))):
            for u in us:
                f.r(u - .25, u + 2.75, 0, 3.75, "alt", T).r(u, u + 2, 0, 3.5, "base" if stage else "metal").r(u + 2, u + 2.75, 0, 3.5, "alt", "other")
                if not stage:
                    f.r(u + 1, u + 1.25, 0, 3.5, "metal", L)
        gable = [(0, 0), (4.75, 4.25), (8, 1)]
        if stage:
            c.floor(0, 24, q0, q0 + 8)
            c.shell(0, 24, q0, q0 + 8, 5.5, side, end, gr=gable, inner=(side, end), floor=False)
            continue
        c.b(0, 24, q0, q0 + .25, 0, 5.5, side, None, None).b(0, .25, q0, q0 + 8, 0, 11, None, sloped_to(end, gable, 5.5), None)
        slopes(c, [(q0 - .8, 5.1), (q0 + 4.75, 10.25), (q0 + 8.7, 6)], -.6, 24.6, "p", tiles=2)
    return c


COPPEROREMINE = [head_house(0), head_house(1), head_house(2), concentrator, crusher, barracks]


# --- diamond mine ---
def niche(f, u, z0=1.25, z1=5.25, w=2.):
    """A brick panel set into a concrete wall."""
    return f.r(u, u + w, z0, z1, "main").r(u + w - .5, u + w, z0, z1, "main", "other").r(u, u + w, z0, z0 + .75, "main", T).r(u, u + w, z1 - .25, z1, "main", "other")


def yard_wall(n, first=1., h=6.5):
    f = Wall("alt").r(0, n, h - .75, h - .5, "alt", "other").r(0, n, 0, .25, "alt", "other")
    for u in np.arange(first, n - 2, 4):
        niche(f, u)
    return f


def diamond_mine(stage):
    """A walled yard: winding tower on stilts, winch house, guard house."""
    if stage == 2:
        return None
    c = Works(stage, 92, 92, 95.75, 192)
    H, P, Q = 6.5, 84, 87

    def along_p(p0, p1, q, first=1., near=True):
        c.b(p0, p1, q, q + 1, 0, H, yard_wall(p1 - p0, first), "alt", "alt")

    def along_q(p, q0, q1, first=1.):
        c.b(p, p + 1, q0, q1, 0, H, "alt", yard_wall(q1 - q0, first), "alt")

    def post(p, q, h=8.):
        c.b(p - .1, p + 1.1, q - .1, q + 1.1, 0, h, "alt")
    along_p(5.5, P + 1, Q, 2)
    along_q(P, 0, 36, 2)
    along_q(P, 66, Q, 2.5)
    along_p(0, P, 0)
    along_q(5.5, 63, Q, 2)
    for at in ((P, 0), (P, Q), (5.5, Q), (0, 0)):
        post(*at)
    if stage:
        return c
    # The guard house.
    p, q = 23, 77
    left, right = Wall("alt").r(0, 99, 0, .25, "alt", "other"), Wall("alt").r(0, 99, 0, .25, "alt", "other")
    for f in (left, right):
        for u in (1, 5):
            f.win(u, u + 3, 7.75, 11.25, 2, 1, "pale", True, deep=.75, sill=.75, wide=.25)
        f.r(0, 99, 12, 12.25, "alt", "other")
    right.r(3.75, 6.5, 0, 5.25, "alt", T).r(4, 6, 0, 5, "metal").r(6, 6.5, 0, 5, "alt", "other").r(5, 5.25, 0, 5, "metal", L).r(4, 6, 4.75, 5, "metal", L)
    c.b(p, p + 10, q, q + 10, 0, 13, left, right, None).b(p, p + 10, q, q + 10, 12, 12, None, None, Wall("roof", T))
    c.rim_(p, p + 10, q, q + 10, 11.75, 13, .75)
    for a in (0, 9):
        for b in (0, 9):
            c.b(p + a - .1, p + a + 1.1, q + b - .1, q + b + 1.1, 12, 14.5, "alt")
    # The winding tower: a concrete tank on four legs with timber braces.
    p, q = 30.5, 24.5
    for a in (12, 0):
        for b in (12, 0):
            c.b(p + a - 1, p + a + 3, q + b - 1, q + b + 3, 0, 2.25, "alt").b(p + a, p + a + 2, q + b, q + b + 2, 2.25, 11.5, "metal")
    for near in (False, True):
        k = .75 if near else 12.5
        for z in (3, 6.25, 9.5):
            c.b(p + 1.5, p + 12.5, q + k, q + k + .75, z, z + 1.25, "wood").b(p + k, p + k + .75, q + 1.5, q + 12.5, z, z + 1.25, "wood")
        c.pipe([(p + 2, q + k, 3.5), (p + 12, q + k, 10)], .35, "metal").pipe([(p + k, q + 2, 10), (p + k, q + 12, 3.5)], .35, "metal")
    left, right = Wall("alt").r(0, 99, 11.75, 12, "alt", "other"), Wall("alt").r(0, 99, 11.75, 12, "alt", "other")
    for f in (left, right):
        for u in (2, 6, 10):
            niche(f, u, 17.5, 21.75)
        f.r(0, 99, 23, 23.25, "alt", "other")
    inner = Wall("alt").r(0, 99, 22.75, 23, "alt", "other")
    c.b(p, p + 14, q + 13, q + 14, 11.5, 24, inner, None, None).b(p + 13, p + 14, q, q + 14, 11.5, 24, None, inner, None)
    c.floor(p + 1, p + 13, q + 1, q + 13, 18, "base")
    # The frame of the other mines stands inside.
    lattice = dict(H=35.75)
    h = Works(stage, 31, 60, 95.75)
    head_frame(h, 8.5, 0, (21,), ((12, 21), (22.5, 30)), **lattice)
    for z in (21,):
        h.b(1.25, 2.75, 1.25, 9, z, z + 1, "metal").b(8.25, 9.75, 1.25, 9, z, z + 1, "metal")
    h.pipe([(2.25, 2.5, 22.5), (2.25, 8.5, 30)], .7)
    head_wheel(h, 0)
    head_frame(h, 1.25, 0, (21,), ((12, 21), (22.5, 30)), **lattice)
    before = h.code.copy()
    x = 55 * 4

    def lay(where):
        c.layer()
        full = np.zeros((c.h, c.w), bool)
        full[:, x:x + h.w] = where
        c._put(full, np.float64(0), np.where(full, np.pad(h.code, [(0, 0), (x, c.w - x - h.w)]), -1))
        c.over[full] = h.over[where]
    head_ropes(h, 0, (4.4, 4.4))
    lay(before != 0)
    c.layer()
    c.b(p, p + 14, q, q + 1, 11.5, 24, left, None, "alt").b(p, p + 1, q, q + 14, 11.5, 24, None, right, "alt")
    # The winch house.
    c.layer()
    a, b = 1.5, 28.5
    left, right = Wall("alt").r(0, 99, 8.25, 8.5, "alt", "other"), Wall("alt")
    niche(niche(left, 3), 7)
    grille(right, 1.75, 17.25, 3.75, 4, 1, "alt", "other", .25)
    for u in range(2, 17, 2):
        right.r(u, u + 1, 4, 7.75, "alt", "other").r(u, u + 1, 4, 4.5, "alt", T).r(u + .75, u + 1, 4.5, 7.75, "soot")
    c.b(a, a + 10, b, b + 18, 0, 9.5, left, right, None).b(a, a + 10, b, b + 18, 8.75, 8.75, None, None, Wall("roof", T))
    c.rim_(a, a + 10, b, b + 18, 8.5, 9.5, .75)
    for m in (0, 9):
        for n in (0, 17):
            c.b(a + m - .1, a + m + 1.1, b + n - .1, b + n + 1.1, 8.5, 11, "alt")
    lay(h.code != before)
    # The near walls.
    c.layer()
    along_p(-4.25, 6.5, 63, 2.75)
    along_q(5.5, 63, 72, 2)
    c.layer()
    along_q(-4.25, 16, 64, 1.5)
    along_p(-4.25, .75, 15.75, 1.5)
    along_q(0, 0, 16)
    along_p(0, P, 0)
    post(0, 0)
    post(0, 15.5, 9)
    post(-4.25, 63, 7.75)
    return c


DIAMONDMINE = [diamond_mine]


# --- lumber mill ---
def lumber_office(c, stage):
    side = Wall("alt").r(0, 99, 0, .25, "alt", "other")
    for u0, u1, n in ((12, 20, 4), (2, 6, 2)):  # shutters between the panes
        side.r(u0 - .25, u1 + .25, 3, 3.75, "alt", T).r(u1 - .75, u1, 3.75, 7.25, "alt", "other").r(u0, u1 - .75, 7, 7.25, "alt", "other")
        w = (u1 - .75 - u0) / n
        for k in range(n):
            a = u0 + k * w
            side.glass(a, a + w * .55, 3.75, 7, 1, 2, "wood", False).r(a + w * .55, a + w, 3.75, 7, "wood")
            side.e(a + w * .55, a + w, 99, .25, 3.75, 7, "wood", "other")
            for z in np.arange(4.25, 7, .75):
                side.r(a + w * .55 + .25, a + w, z, z + .25, "wood", L)
    end = Wall("alt").r(0, 99, 0, .25, "alt", "other").win(4.75, 8.75, 3.25, 7.5, 2, 2, "wood", True, deep=.75, sill=0)
    end.r(4, 9.25, 2, 3.5, "main").r(4, 9.25, 3.25, 3.5, "main", T).r(4, 9.25, 2, 2.25, "main", "other")
    p, q = 29.5, 6.5
    if stage:
        return c.shell(p, p + 22, q, q + 12, 9, side, end, gr=[(0, 1), (5, 3.5), (12, 0)])
    c.b(p, p + 22, q, q + .25, 0, 9.75, side, None, None).b(p, p + .25, q, q + 12, 0, 14, None, sloped_to(end, [(0, .75), (5, 3.5), (12, 0)], 9), None)
    slopes(c, [(q - .8, 9.5), (q + 5, 12.9), (q + 12.6, 9)], p - .5, p + 22.5, "p", tiles=2)
    return c.b(p - .5, p + 22.5, q - .85, q - .8, 8.75, 9.5, "metal", None, None)


def saw_hall(c, stage):
    """An open hall: slatted gable, low wall in front, two dust towers."""
    p, q = 4, 28
    low = Wall("alt").r(0, 99, 0, .25, "alt", "other")
    right = Wall("alt").r(0, 99, 0, .25, "alt", "other").e(3.5, 34, 6, .25, .25, 8, "alt", "other")
    for a in (31, 13):
        c.b(p + a, p + a + 2, q, q + 2, 0, 16 if stage else 13 if a == 13 else 9, "alt")
        if stage:
            continue
        c.b(p + a, p + a + 2, q + 31, q + 33, 0, 8, "alt")
    c.b(p, p + 11.5, q + 33, q + 34, 0, 7.5, low, "alt", "alt").b(p, p + 13, q, q + 1, 0, 6.5 if not stage else 7.5, low, None, "alt").b(p, p + 1, q, q + 34, 0, 8, None, right, "alt")
    if stage:
        return c

    def roof(v):
        return 9.5 + (17 - np.abs(v - 17)) / 17 * 8.75
    for a in np.arange(1, 32, 2):
        if a < 13:
            z0 = 6.5
        else:
            z0 = 6
        if not 12.5 < a < 15:
            c.b(p + a, p + a + .75, q + .25, q + .75, z0, roof(a) - .4, "metal")
    c.b(p + 15, p + 31, q + .1, q + .9, 5.75, 6.75, "metal")
    slopes(c, [(p - 1, 9.15), (p + 17, 18.5), (p + 35, 9.15)], q - .75, q + 34.75, "q", tiles=2)

    def verge(u, z, tone):
        top = 9.15 + (18 - np.abs((u + .5) / 4 - 18)) / 18 * 9.35
        return np.where((z / 4 < top - .25) & (z / 4 > top - 1.25), MATS["metal"][L], np.where((z / 4 <= top) & (z / 4 > top - 1), MATS["metal"][T], -1))
    c.b(p - 1, p + 35, q - .8, q - .75, 7, 19.5, verge, None, None).b(p - 1.05, p - 1, q - .75, q + 34.75, 8.25, 9.25, None, "metal", None)
    for b, d, top, deep in ((55.5, 7.5, 21.5, 9), (49, 8, 35.5, 12)):
        a = 7
        f = []
        for _ in range(2):
            w = Wall("alt").r(0, 99, top - 5, top - 4.25, "metal").r(0, 99, top - 5.25, top - 5, "alt", "other").r(0, 99, top - 3, top - 2.25, "metal").r(0, 99, top - 3.25, top - 3, "alt", "other")
            f.append(w)
        if top > 30:
            grille(f[1], 2.25, 5.75, 22, 27, .75, "alt", "other", .25)
            f[1].r(2, 6, 21.5, 22, "alt", T)
        c.b(a, a + deep, b, b + d, 5, top - 1, f[0], f[1], None).b(a, a + deep, b, b + d, top - 1.5, top - 1.5, None, None, Wall("roof", T))
        c.rim_(a, a + deep, b, b + d, top - 1.5, top, 1)
    return c


def lumber_mill(stage):
    if stage == 2:
        return None
    c = Works(stage, 64, 77, 78, 128)
    if not stage:
        H, P, Q = 4.75, 60, 61
        face = Wall("alt").r(0, 99, H - .75, H - .5, "alt", "other").r(0, 99, 0, .25, "alt", "other")

        def post(p, q, w=2, h=7):
            c.b(p, p + w, q, q + w, 0, h, "alt").b(p - .1, p + w + .1, q - .1, q + w + .1, h - 1.25, h - .5, "alt")
        c.b(P, P + 1, 0, 10, 0, H, "alt", face, "alt").b(P, P + 1, 19, Q, 0, H, "alt", face, "alt")
        c.b(0, P + 1, Q, Q + 1, 0, H, face, "alt", "alt")
        c.b(0, P, 0, 1, 0, H, face, "alt", "alt").b(0, 1, 0, 11, 0, H, "alt", face, "alt").b(0, 1, 19, Q, 0, H, "alt", face, "alt")
        for at in ((0, 10), (0, 18), (P - .5, 10), (P - .5, 18), (P - .5, Q - .5), (P - .5, -.5), (-.5, Q - .5)):
            post(*at)
        post(-.1, -.1, 1.25, 6)
    lumber_office(c, stage)
    return saw_hall(c, stage)


LUMBERMILL = [lumber_mill]


# --- water treatment ---
WATER = "industries/tropical/64/waterprocessingplant"


def drum(c, x, y, cell):
    """A steel tank with a round top, standing at x, y."""
    p, q = c.on(x, y)
    c.layer()
    before = c.code.copy()
    c.code[:] = 0
    c.turned(p, q, [(0, 5.4), (.5, 5.5), (11.25, 5.5), (12.75, 5.2), (14, 4.3), (15, 2.9), (15.6, 1.2), (15.7, .5)], "wood", ramp=(-2, None))
    m = c.code > 0
    c.code[~m] = before[~m]
    soft(c, WATER, cell, m, lambda a, b: (abs(a - x) < 5.5) & (b > y - 16.5) & (b < y + 3))
    for z in (4, 8, 11.5):  # seams
        ring = np.abs((c.py + .5) / 4 - (y - z + np.sqrt(np.maximum(1 - ((c.px + .5) / 4 - x) ** 2 / 5.5 ** 2, 0)) * 2.75)) < .15
        c.tint[m & ring & (np.abs((c.px + .5) / 4 - x) < 5.5)] -= 40
    c.tint[m] = np.maximum(c.tint[m], 0)
    return c.round(p, q, .75, 15.6, 16.6, "metal", ramp=(-.3, .3))


def cabin(c, p, q, z):
    left = Wall("alt").r(0, 99, z, z + .25, "alt", "other").r(0, 99, z + 8.25, z + 8.5, "alt", "other")
    right = Wall("alt").r(0, 99, z, z + .25, "alt", "other").r(0, 99, z + 8.25, z + 8.5, "alt", "other").win(2, 8, z + 1.5, z + 7.25, 3, 2, "pale", True, deep=.75, sill=.75, wide=.25)
    left.r(5, 5.25, z + .25, z + 8.25, "alt", "other")
    top = Wall("alt", T)
    c.b(p, p + 10, q, q + 10, z, z + 9.5, left, right, top)
    m = MATS["alt"]
    return c.surface(p, p + 10, q, q + 10, lambda a, b: np.full(a.shape, z + 9.5 + .01), lambda a, b: np.where((np.abs(a - p - 6) < .3) | (np.minimum.reduce([a - p, p + 10 - a, b - q, q + 10 - b]) < .3) & (np.minimum(a - p, b - q) > .3), m[R], m[T]))


def goose(c, x0, y0, z0, run, high, z1):
    """A pipe that rises from (x0, y0), crosses along q and goes down again to z1. high: height of the crossing."""
    p, q = c.on(x0, y0, z0)
    c.pipe([(p, q, z0), (p, q, high), (p, q + run, high), (p, q + run, z1)], 1.5, "wood")
    m = MATS["wood"]
    for a, z in ((q, high - 2.2), (q + run, high - 2.2)):  # flanges
        c.round(p, a, 1.8, z, z + .5, "wood", None, ramp=(-.3, .3))
    return m


def filters(stage):
    """Two cabins on lattice masts, three tanks."""
    c = Works(stage, 27, 53.5, 64)
    masts = (0, 14, 24), (0, 0, 16)
    for p, q, z in masts:
        pylon(c, p, q, 0, z, sides="LR" if stage == 2 else "rlLR")
        if stage < 2:
            c.b(p - .5, p + 7.5, q - .5, q + 7.5, z - .75, z, "metal")
            cabin(c, p - 1.5, q - 1.5, z)
    if stage == 2:
        return c
    if not stage:
        for x, y, top in ((24.5, 24.5, 8), (30.5, 27.5, 11)):
            p, q = c.on(x, y, 25.5)
            high = 25.5 + y - top
            c.pipe([(p, q, 25.5), (p, q, high), (p, q + 14, high), (p, q + 14, 33.5)], 1.5, "wood")
            for a, z in ((q, 25.5), (q + 14, 33.5)):
                c.round(p, a, 2, z, z + .6, "wood", ramp=(-.3, .3))
        drum(c, 50.5, 48.25, (1, 1))
        drum(c, 40.5, 53.25, (1, 1))
    return drum(c, 30.5, 58.25, (1, 1))


def pump_yard(stage):
    """A tank, bent pipes on a lattice frame, settling basins under glass."""
    c = Works(stage, 32, 60, 64)

    def bend(x, y, z, top, low):
        """Rises at x from y (height z) up to where it is seen at `top`, goes 24 along q and down to height `low`."""
        p, q = c.on(x, y, z)
        high = z + y - top
        c.pipe([(p, q, z), (p, q, high), (p, q + 24, high), (p, q + 24, low)], 1.5, "wood")
        for a in (q, q + 24):
            c.round(p, a, 1.85, high - 3, high - 2.4, "wood", None, ramp=(-.3, .3))
        if not z:
            c.round(p, q, 2, 0, .75, "wood", ramp=(-.3, .3))
    # The flat lattice frame.
    p, q = c.on(23, 47.5)
    for a in (6, 0):
        c.b(p, p + 1, q + a, q + a + 1, 0, 28.5, "metal")
    for k in range(4):
        c.pipe([(p + .5, q + .5, k * 7 + .3), (p + .5, q + 6.5, k * 7 + 6.8)], .35, "metal", split=-.2).pipe([(p + .5, q + 6.5, k * 7 + .3), (p + .5, q + .5, k * 7 + 6.8)], .35, "metal", split=-.2)
    bend(12.5, 34.5, 15.7, 22, 0 if stage == 2 else 9)
    drum(c, 12.5, 50.25, (66, 1))
    if stage == 2:
        return c
    if not stage:
        c.layer()
        bend(18.5, 54.5, 0, 25, 0)
    # The raised tank.
    c.layer()
    p, q = c.on(34, 46)
    for a in (5, 0):
        for b in (7, 0):
            c.b(p + a, p + a + 1, q + b, q + b + 1, 0, 3, "metal")
    lid = Wall("alt").r(0, 99, 8, 8.25, "alt", "other").r(0, 99, 3, 3.25, "alt", "other")
    c.b(p, p + 6, q, q + 8, 3, 9, lid, lid, "alt")
    c.rim_(p, p + 6, q, q + 8, 9, 9.25, .5)
    if not stage:
        a, b = c.on(36.5, 34, 9)
        c.round(a, b, 2, 9, 9.7, "wood", ramp=(-.3, .3))
        x, y = c.spot(a, b, 9.7)
        c.pipe([(a, b, 9.7), (a, b, 32)], 1.5, "wood")
        c.layer()
        bend(22.5, 55.5, 0, 33, 0)
        # What lies behind the third pipe's crossing is hidden, the crossing of the second one is not.
    for x, y in ((51.5, 54.5), (47.5, 56.5)):
        a, b = c.on(x, y)
        c.layer().round(a, b, 1.5, 0, 9, "wood", ramp=(-.3, .3)).round(a, b, 1.9, 0, .75, "wood", ramp=(-.3, .3))
    p0, q0 = c.on(34, 58.5, 1)
    w, g = MATS["wood"], MATS["glass"]
    for k in (3, 2, 1, 0):
        q = q0 + 6.35 * k

        def cover(a, b, q=q):
            s, t = a - p0, b - q
            out = np.full(a.shape, g[T])
            out[np.abs((s - t * .9) % 7 - 3) < .3] = g[R]
            out[(np.abs(s - 4.75) < .13) | (np.abs(t - 2.6) < .13)] = w[R]
            edge = np.minimum.reduce([s, 9.5 - s, t, 5.2 - t])
            out[edge < .75] = w[T]
            out[(edge < .25) & ((s < .25) | (t < .25))] = w[R]
            return out
        c.layer().surface(p0, p0 + 9.5, q, q + 5.2, lambda a, b: 1 + (a - p0) * .55, cover)
        c.b(p0 - .05, p0, q, q + 5.2, .4, 1, None, Wall("wood", L), None)
    return c


WATERPROCESSINGPLANT = [filters, pump_yard]


# --- water tower ---
def water_tower(stage):
    c = Works(stage, 32, 72, 74)
    if stage == 2:
        pylon(c, 14, 0, 0, 17.5, sides="LR")
        pylon(c, 0, 14, 0, 17.5, sides="LR")
        return pylon(c, 0, 0, 0, 17.5, sides="R")
    top = 37.5 if stage else 47.5
    for p, q in ((14, 14), (14, 0), (0, 14), (0, 0)):
        pylon(c, p, q, 0, 21)
    x, y, r = 31.75, 61.5, 21.25
    p, q = c.on(x, y)
    face = Wall("wood", R)
    for z in np.arange(top, 20, -10):
        face.r(-99, 99, max(z - 6, 19.5), z, "metal", R).r(-99, 99, z - .75, z, "metal", T).r(-99, 99, z - 1, z - .75, "metal", L).r(-99, 99, z - 6, z - 5.75, "metal", L)
        for a in np.arange(-40, 41, 4):  # bolts on the hoops
            face.r(a, a + .5, z - 3.5, z - 3, "metal", T)
        for a in (-24, -8, 8, 24):  # joints of the plates
            face.r(a + (z % 20 > 10) * 8, a + (z % 20 > 10) * 8 + .25, z - 10, z - 6, "wood", L)
    c.layer().round(p, q, r, 19.5, top, face, None, ramp=(-2, None))
    cx, cy = (c.px + .5) / 4 - x, (c.py + .5) / 4 - (y - top)
    d = np.hypot(cx, cy * 2)
    lid, side = d < r - 1, (d >= r) & (c.code > 0) & (cy > 0) & ((c.py + .5) / 4 < y - 19.5 + np.sqrt(np.clip(r ** 2 - cx ** 2, 0, None)) / 2)
    c.ring(p, q, r, top, "metal", T, 1)
    m = MATS["wood"]
    if stage:
        c._put(lid, np.float64(top * 4 + 1), np.where((d > r - 2) & (cy < 0), MATS["metal"][R], m[L]))
        inside = lid & ((cx / (r - 1)) ** 2 + ((cy - 7) * 2 / (r - 1)) ** 2 < 1)
        c._put(inside, np.float64(top * 4 + 2), np.full(d.shape, m[L]))
    else:
        c._put(lid, np.float64(top * 4 + 1), np.full(d.shape, m[T]))
        # A flat dome: its seams meet a little above the middle.
        for a in np.radians((8, 62, 118, 172, 236, 304)):
            t = np.linspace(0, 1, 60)
            sx, sy = np.cos(a) * t * (r - 1), np.sin(a) * t * (r - 1) / 2 - 3 * (1 - t ** 2)
            for u, v in zip(sx, sy):
                near = lid & (np.abs(cx - u) < .2) & (np.abs(cy - v) < .2)
                c._put(near, np.float64(top * 4 + 2), np.full(d.shape, m[R]))
        hatch = lid & (np.hypot(cx, (cy + 3) * 2) < 2.2)
        c._put(hatch, np.float64(top * 4 + 3), np.where(cx + cy < 0, m[R], m[T]))
        c._put(lid & (d > r - 1.5) & (cy < 0), np.float64(top * 4 + 3), np.full(d.shape, MATS["metal"][L]))
    cell = (1, 1 + 75 * stage)
    rim = y - top

    def out(a, b):
        return np.hypot(a - x, (b - rim) * 2) > r
    lips = np.isin(c.code, (MATS["metal"][T],))
    soft(c, "industries/tropical/64/watertower", cell, lid & ((c.code == m[L]) if stage else ~lips), lambda a, b: ~out(a, b))
    return soft(c, "industries/tropical/64/watertower", cell, side & ~lips & (cy > 0), lambda a, b: out(a, b) & (b > rim))


WATERTOWER = [water_tower]
