"""Industries of the arctic climate. Units are pixels of the 1x sprite."""
import numpy as np
from housekit import L, MATS, R, T, House, Wall, px  # noqa: F401
from industries_temperate import NOTHING, cattle_barns, hay_barn, pig_pen, silos, slopes, trusses  # noqa: F401
from workskit import Shed, Works, boards, grille, melt, ribs  # noqa: F401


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
