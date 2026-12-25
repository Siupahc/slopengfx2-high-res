"""What stands on the ground round the houses and cannot be enlarged by rule: rails, beds, logs, benches. Keys: sheet, column.
Every function gets the Ground and the stage. Coordinates are pixels of the 1x sprite."""
import numpy as np
from housekit import L, MATS, R, T, House, Wall

F = "fence"


def rails(g, posts, y=.75):
    """A fence with rails: posts (x, top, bottom) in order, a rail from one to the next."""
    c = g.house
    c.layer()
    for (xa, ta, _), (xb, tb, _) in zip(posts, posts[1:]):
        tone = MATS[F][R if xa < xb and tb < ta or xa > xb and tb > ta else L]
        for high in (y, y + 2):
            c.strip(xa + .5, ta + high, xb + .5, tb + high, [MATS[F][T], tone])
    for x, t, b in posts:
        g.post(x, t, b - t)


def tube(g, x0, y0, x1, y1, r, mat, end="fence", rings=()):
    """A thick pipe or log lying on the ground: from its front end x0, y0 (middle) to the back end."""
    c = g.house
    c.layer()
    m = MATS[mat]
    n = int(max(abs(x1 - x0), abs(y1 - y0)) * 8)
    k = r * 4
    for i in np.linspace(1, 0, n):
        x, y = (x0 + (x1 - x0) * i) * 4, (y0 + (y1 - y0) * i) * 4
        d = np.hypot(c.px + .5 - x, c.py + .5 - y)
        side = (c.py + .5 - y) + .35 * (c.px + .5 - x)
        code = np.where(side < -.45 * k, m[T], np.where(side < .4 * k, m[R], m[L]))
        code = np.where((side > -.75 * k) & (side < -.6 * k), m[T], code)
        if any(abs(i - a) < .012 for a in rings):
            code[:] = m[L]
        c._put(d < k, 0, code)
    d = np.hypot((c.px + .5 - x0 * 4) * 1.15, c.py + .5 - y0 * 4)
    e = MATS[end]
    c._put(d < k * .95, 0, np.where(d > k * .75, e[L], np.where(d > k * .45, e[T], np.where(d > k * .25, e[R], e[T]))))


def bed(g, x, y, dp, dq, h=1.5):
    """A flower bed with a low wall; x, y: its lowest corner."""
    c = g.house
    c.layer()
    c.put(x, y, dp, dq, h, "brick", "same", "brick")
    p, q = c.fx / 4 - x + 2 * (c.fy / 4 - y), x - c.fx / 4 + 2 * (c.fy / 4 - y)
    pp, qq = c.ground()
    # Points of the soil, seen a little below the rim; the two back rims hide nothing, the front ones do.
    pp, qq = pp - h, qq - h
    inner = (pp > p / 2 + 1) & (pp < p / 2 + dp - 1) & (qq > q / 2 + 1) & (qq < q / 2 + dq - 1)
    c.code[inner] = MATS["grass"][T]
    c.code[inner & (pp > p / 2 + dp - 1.75)] = MATS["brick"][R]
    c.code[inner & (qq > q / 2 + dq - 1.75)] = MATS["brick"][L]


def mall(g, stage):
    if stage == 0:
        g.house.code[g.house.code == MATS["grass"][T]] = MATS["concrete"][T]
        bed(g, 41.25, 73.75, 9, 18.5)
        bed(g, 89.25, 70.75, 17, 9)
        # The mall brings its own rims: only soil is left to see.
        g.house.code[np.isin(g.house.code, MATS["brick"])] = MATS["grass"][T]


def chalk(g, *lines, ring=None):
    """White lines on grass, half a pixel wide. lines: (p0, p1, q0, q1), flat in one direction."""
    c = g.house
    p, q = c.ground()
    m = np.zeros(p.shape, bool)
    for p0, p1, q0, q1 in lines:
        m |= (p >= p0) & (p < max(p1, p0 + .5)) & (q >= q0) & (q < max(q1, q0 + .5))
    if ring:
        m |= np.abs(np.hypot(p - ring[0], q - ring[1]) - ring[2]) < .3
    c.over[m] = (252, 252, 252, 255)


def rugby(g, stage):
    if stage == 0:
        chalk(g, *((3.25 + 8 * k, 0, 15.25, 51.75) for k in range(8)), (3.25, 59.75, 15.25, 0), (3.25, 59.75, 51.25, 0))


def football(g, stage):
    if stage == 0:
        chalk(g, *((p, 0, 15.75, 48.25) for p in (10.75, 30.75, 50.75)), (10.75, 51.25, 15.75, 0), (10.75, 51.25, 47.75, 0),
              *((p, 0, 27.25, 38.25) for p in (17, 44.5)), *((a, a + 6.5, q, 0) for a in (10.75, 44.5) for q in (27.25, 37.75)), ring=(31, 32.25, 4.75))


def bench(g, stage):
    """The covered bin store beside the large houses."""
    if stage == 0:
        c = g.house
        c.layer()
        c.put(51, 33, 6, 6, 1.75, "brick", "same", "brick")
        c.put(51, 31.5, 4.75, 4.75, .5, "brick", Wall("brick", L), "brick")


def garden(g, stage):
    if stage:
        return
    c = g.house
    rails(g, [(40, 24, 28), (44, 26, 30), (48, 28, 32)])
    rails(g, [(22, 35, 39), (26, 37, 41), (30, 39, 43), (34, 41, 45), (38, 39, 43)])
    # A pump on a stone slab.
    c.layer()
    m = MATS["brick"]
    c.put(53.5, 34.25, 3, 3, .75, "brick", "same", Wall("brick", R))
    c.tube(53.5, 32.5, 1.6, 0, 4.5, "brick", "brick")
    c.tube(53.5, 32.5, 1.1, 4.5, 5.25, "brick", "fence")
    c.layer()
    c.strip(50.75, 29.75, 52.25, 29.75, [m[T], m[L]])
    c.strip(50.75, 30.25, 51.25, 30.25, [m[L], m[L]])
    c.strip(54, 28, 56.25, 27, [m[T], m[R]])


def lumber(g, stage):
    if stage == 0:
        tube(g, 6.5, 31.6, 20.5, 24.6, 1.75, "brick", "fence", (.33, .66))
        # Trunks in a pile.
        tube(g, 45.5, 39, 50, 36.2, 1.4, F)
        tube(g, 35.5, 40.8, 46.5, 35.2, 1.35, F)
        tube(g, 32, 41.6, 43.5, 35.6, 1.35, F)
        tube(g, 33.5, 39.4, 44.5, 34, 1.3, F)


def oil_field(g, stage):
    """Two pipes and the mouth of the well."""
    c = g.house
    m = MATS[F]
    x, y = (c.px + .5) / 4 - 22.5, ((c.py + .5) / 4 - 52.6) * 1.55
    d = np.hypot(x, y)
    c.layer()
    c._put(d < 4.2, 0, np.where(d < 2.6, 1, np.where(d < 2.9, m[L], np.where(d > 3.9, np.where(x - y < 0, m[R], m[L]), np.where(x + y > 1.5, m[R], m[T])))))
    a = np.degrees(np.arctan2(y, x)) % 45  # bolts
    c._put((np.abs(d - 3.4) < .16) & (np.abs(a - 22) < 4), 0, np.full(d.shape, m[L]))
    for ends in ((16.6, 47.7, 37.4, 37.4), (30.7, 55.2, 51.4, 44.9)):
        tube(g, *ends, .85, F, F, (.25, .5, .75))


SPOTS = {**{(f"i-{c}/oilwells", 0): oil_field for c in ("temperate", "arctic", "tropical")},
         ("temperate/2x2_mallandstadia", 0): mall, ("temperate/2x2_mallandstadia", 1): rugby, ("temperate/2x2_mallandstadia", 2): football,
         ("arctic/largehouses", 0): bench, ("arctic/largehouses", 1): bench,
         ("arctic/houses", 2): garden, ("arctic/houses", 3): lumber}
