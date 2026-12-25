"""Buoy and bulldozer for pixelkit. x forward, y right, z up."""
import numpy as np
from pixelkit import Pen, between, dimetric
from spritekit import box, cut, cyl, ellipsoid, intersect, prism, union

FOAM = [(216, 244, 252), (100, 132, 168), (96, 128, 164), (72, 100, 144), (68, 96, 140)]  # palette animation, bright to dim


def cone(z0, z1, r0, r1):
    def f(p):
        r = np.hypot(p[:, 0], p[:, 1])
        t = np.clip((p[:, 2] - z0) / (z1 - z0), 0, 1)
        return np.maximum(np.maximum(r - (r0 + (r1 - r0) * t), p[:, 2] - z1), z0 - p[:, 2]) * .7
    return f


def buoy():
    """64 x 31 like a water tile; the buoy stands in the middle of it."""
    size = (64, 31)
    p = Pen([cyl(2, (0, 0, 1.6), 3.9, 2.9, .25), cone(4.4, 5.9, 3.7, 2.4), cone(5.8, 10.2, 1.75, 1.25), cone(10.1, 12.2, 1.6, 1.0),
             ellipsoid((0, 0, 12.6), (.75, .75, .9))], 1, matrix=dimetric(1, size, at=(32, 16.2)), size=size)
    side = p.east
    tank = p.who == 0
    p.put(tank, "boat", np.where(side > .75, 3, np.where(side > .05, 2, np.where(side > -.6, 1, 0))))
    p.put(tank & (p.nz > .5), "boat", 5)
    band = tank & between(p.z, 1.5, 2.8) & (p.nz < .5)
    p.put(band, "grey", np.where(side > .75, 12, np.where(side > .05, 11, np.where(side > -.6, 9, 7))))
    p.put(p.level(p.z, 1.5, tank), "boat", 0)
    p.put(p.border(tank & (p.nz > .5), "b"), "boat", 6)
    neck = p.who == 1
    p.put(neck, "boat", np.where(side > .5, 5, np.where(side > -.35, 4, 2)))
    p.put(p.border(neck, "b"), "boat", 1)
    # lattice: legs at the corners, braces between them, the far legs show through
    mast = p.who == 2
    p.kind[mast], p.on[mast] = -1, False
    ring = [(r * np.cos(a), r * np.sin(a)) for a in np.radians((45, 135, 225, 315)) for r in (1,)]
    lo, hi, r0, r1 = 5.7, 10.3, 2.0, 1.35
    foot, top = [(x * r0, y * r0, lo) for x, y in ring], [(x * r1, y * r1, hi) for x, y in ring]
    order = sorted(range(4), key=lambda k: p.project(foot[k])[1])  # far to near
    back, near = order[0], order[-1]
    p.wire([foot[back], top[back]], "boat", 0, 1)
    for k in range(4):
        if k == near or (k + 1) % 4 == near:
            a, b = k, (k + 1) % 4
            bright = p.project(foot[a])[0] + p.project(foot[b])[0] > 2 * 32 * 4
            tone = 3 if bright else 1
            at = [0, .36, .7, 1]
            for i in range(3):
                q0 = [np.array(foot[k_]) + (np.array(top[k_]) - np.array(foot[k_])) * at[i] for k_ in (a, b)]
                q1 = [np.array(foot[k_]) + (np.array(top[k_]) - np.array(foot[k_])) * at[i + 1] for k_ in (a, b)]
                p.wire([q0[i % 2], q1[1 - i % 2]], "boat", tone)
                p.wire([q1[0], q1[1]], "boat", tone)
    for k in order[1:]:
        x = p.project(foot[k])[0]
        p.wire([foot[k], top[k]], "boat", 2 if x < 127 else 4 if x > 129 else 5, 1)
        p.wire([foot[k], top[k]], "boat", 1 if x < 127 else 3, 1, shift=1)
    head = p.who == 3
    p.put(head, "boat", np.where(side > .5, 5, np.where(side > -.2, 4, np.where(side > -.7, 2, 0))))
    p.put(p.border(head, "b"), "boat", 1)
    p.put(p.who == 4, "boat", np.where(side > .2, 6, 5))
    img = p.image()
    # foam: the swell comes from the left, as in the 1x
    y, x = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    cx, cy = p.project((0, 0, -1.3))
    u, v = (x + .5 - cx) / 4, (y + .5 - cy) / 2
    r, a = np.hypot(u, v), np.degrees(np.arctan2(v, u))
    free = (img == (0, 0, 255)).all(-1)
    for lo, hi, a0, a1, tone in ((3.8, 4.7, 105, 200, 0), (4.7, 5.6, 112, 196, 2), (5.6, 6.6, 120, 188, 4), (3.8, 4.6, 78, 105, 1),
                                 (4.6, 5.3, 66, 108, 3), (3.8, 4.6, 40, 78, 3), (3.8, 5.0, -24, 14, 2), (5.0, 5.6, -16, 8, 4), (3.8, 4.5, 200, 224, 3)):
        bow = hi - (hi - lo) * np.abs((a % 360 if a1 > 180 else a) - (a0 + a1) / 2) / ((a1 - a0) / 2) * .8
        b = a % 360 if a1 > 180 else a
        img[free & (r >= lo - .3) & (r < bow) & (b > a0) & (b < a1)] = FOAM[tone]
    return img


def bulldozer(view):
    """Yellow crawler: cab at the back, bonnet with exhaust, tracks on both sides, the blade in front."""
    size = (19, 15)
    tracks = [prism(1, [(-6.6, .5), (-5.4, 2.4), (4.2, 2.4), (5.2, 1.2), (4.4, 0), (-5.6, 0)], *y, .25) for y in ((1.7, 3.4), (-3.4, -1.7))]
    body = union(box(-5.6, 4.4, -1.8, 1.8, .8, 3.2), box(-1.0, 4.4, -1.5, 1.5, 3, 4.6, .2))
    cab = box(-5.8, -1.2, -2.1, 2.1, 3.0, 7.0, .15)
    roof = box(-6.2, -.8, -2.5, 2.5, 6.9, 7.5, .1)
    arc = intersect(cut(cyl(1, (3.0, 0, 1.9), 4.1, 4.3), cyl(1, (3.0, 0, 1.9), 3.5, 5)), box(4.8, 9, -4.4, 4.4, -.5, 3.8))
    arms = union(box(1, 6.4, 3.4, 3.9, .7, 1.4), box(1, 6.4, -3.9, -3.4, .7, 1.4))
    ripper = box(-7.4, -6.2, -2.4, 2.4, .8, 1.5)
    p = Pen([union(*tracks), body, cab, roof, arc, arms, ripper], view, matrix=dimetric(view, size, at=(9.5, 9.8 if view in (3, 5) else 9.4)), size=size)
    lit = p.lit == "light"
    wall = np.abs(p.nz) < .5
    end = np.abs(p.nx) > .6  # the front or back

    def yellow(where, light, dark, top):
        tone = np.where(p.nz > .5, top, np.where(p.east > 0, light, dark))
        p.put(where, "yellow", tone)
    track = p.who == 0
    p.put(track, "grey", np.where(p.nz > .5, 3, 1))
    p.put(track & ~(np.abs(p.ny) > .6) & (np.floor((p.x + p.z) * 1.4) % 2 == 0), "grey", 0)
    inside = track & (np.abs(p.ny) > .6) & between(p.z, .55, 1.95) & between(p.x, -5.4, 4.1)
    p.put(inside, "yellow", 7 if lit else 4)
    p.put(inside & ((p.x + 5.4) % 1.9 < .8) & between(p.z, .7, 1.5), "grey", 1)
    p.put(p.border(inside, "t"), "yellow", 9 if lit else 6)
    yellow(p.who == 1, 8, 5, 9)
    grill = (p.who == 1) & wall & (p.z > 3.1) & (p.x > -1) & (np.abs(p.ny) > .6)
    p.put(grill & (np.floor((p.x + 5) * 1.6) % 2 == 0) & between(p.z, 3.3, 4.2), "grey", 1)
    nose = (p.who == 1) & wall & end & (p.nx > 0)
    p.put(nose & between(p.z, 2.6, 4.2) & (np.abs(p.y) < 1.1), "grey", 1)
    p.put(p.border((p.who == 1) & (p.nz > .5), "b"), "yellow", 10)
    yellow(p.who == 2, 8, 5, 9)
    for face, c, half in ((np.abs(p.ny) > .6, p.x + 3.5, 1.9), (end, p.y, 1.7)):
        pane = (p.who == 2) & wall & face & between(p.z, 4.2, 6.6) & (np.abs(c) < half)
        p.put(pane, "glass", np.where(p.z > 5.6, 0, np.where(p.z > 4.9, 1, 3)))
        p.put(p.border(pane, "b"), "glass", 4)
        if half == 1.9:
            p.put(p.upright(c, .1, pane), "yellow", 6)
    yellow(p.who == 3, 9, 6, 9)
    p.put(p.border((p.who == 3) & (p.nz > .5), "tr" if lit else "tl"), "yellow", 10)
    blade = p.who == 4
    p.put(blade, "steel", np.where(p.z > 2.7, 0, np.where(p.z > 1.7, 1, np.where(p.z > .7, 2, 4))))
    back = blade & (p.nx < -.2)
    p.put(back, "yellow", 7 if lit else 4)
    p.put(blade & (np.abs(p.ny) > .6), "yellow", 7 if lit else 4)
    p.put(blade & (p.nz > .6), "yellow", 9)
    p.put(p.border(blade & (p.nx > .2), "b"), "grey", 9)
    yellow(p.who == 5, 7, 4, 8)
    p.put(p.who == 6, "grey", np.where(p.nz > .5, 2, 1))
    if view in (1, 7):  # tail lamps
        for y in (-1.6, 1.6):
            i, j = np.floor(p.project((-5.7, y, 2.6))).astype(int)
            p.kind[j:j + 2, i - 1:i + 1], p.val[j:j + 2, i - 1:i + 1] = 6, 3
    else:
        for y in (-1.3, 1.3):
            i, j = np.floor(p.project((4.5, y, 4.4))).astype(int)
            p.kind[j:j + 2, i - 1:i + 1], p.val[j:j + 2, i - 1:i + 1] = 2, 14
    p.wire([(1.8, -.7, 4.6), (1.8, -.7, 7.6)], "grey", 2, 1)
    p.wire([(1.8, -.7, 4.6), (1.8, -.7, 7.6)], "grey", 0, 1, shift=1)
    p.wire([(1.8, -.7, 4.6), (1.8, -.7, 6.4)], "grey", 1, 1, shift=2)
    p.wire([(1.8, -.7, 4.6), (1.8, -.7, 6.4)], "grey", 3, 1, shift=-1)
    return p.image()
