"""Temperate steam engines for pixelkit. Units and rules as in engines.py.

The yardstick is upstream's own 4x Ginzu A4, which exists for the views E and W only: bands on the boiler that meet in
a checkerboard, light straps round it, a light line along the running board, rivets, spoked wheels with a light tyre.
"""
import numpy as np
from pixelkit import Pen, between
from spritekit import box, cut, cyl, ellipsoid, intersect, mirror_y, prism, union
from engines import L, side_window
import upstream

# Tone of a round boiler by the angle of its surface: 0 straight up, growing to the side p.s grows to.
ROUND = {2: ([-60, -25, 0, 22, 38, 50, 65, 80, 95, 115], [.8, 1.3, 2.2, 3.7, 5.3, 4.3, 3.1, 2.1, .9, 0]),
         1: ([-60, -20, 10, 35, 55, 75, 95, 120], [.7, 1.5, 2.6, 4.3, 5.2, 3.7, 2.2, .5]),
         3: ([-120, -90, -65, -40, -10, 15, 35, 60], [0, .3, .8, 1.4, 2.4, 3.8, 5.2, 4]),
         0: ([-90, -50, -15, 15, 35, 55, 90], [.4, 1.4, 2.6, 3.8, 5.2, 4.6, 3])}


def rounded(p, where, ramp="cc", scale=1.0, base=0.0, dither=True):
    """Bands round a boiler, with a checkerboard where two bands meet, as on upstream's A4."""
    side = p.ny if p.view in (0, 1, 2, 7) else -p.ny
    kind = {5: 1, 6: 2, 7: 3, 4: 0}.get(p.view, p.view)
    v = np.interp(np.degrees(np.arctan2(side, p.nz)), *ROUND[kind]) * scale + base
    if dither:
        f = v - np.floor(v)
        v = np.where(between(f, .36, .64), np.floor(v) + (p.px + p.py) % 2, np.rint(v))
    p.put(where, ramp, np.rint(v))


def wheels(xs, radius, y=3.2, half=.35):
    return mirror_y(union(*[cyl(1, (x, y, radius), radius, half, .05) for x in xs]))


def paint_wheels(p, who, xs, radius, ramp="grey", spokes=10):
    here = p.who == who
    p.put(here, "grey", 0)
    dark = p.lit == "dark"
    for x in xs:
        d, a = np.hypot(p.x - x, p.z - radius), np.arctan2(p.z - radius, p.x - x)
        disc = here & (np.abs(p.ny) > .5) & (d < radius + .1)
        big = radius > 1.4
        if big:
            spoke = np.cos(a * spokes) > .1
            p.put(disc, ramp, np.where(spoke, 2 if ramp == "red" else 4, 0) - (dark and ramp != "red"))
            p.put(disc & (d < .55), ramp, 3 if ramp == "red" else 6)
        else:
            p.put(disc, "grey", 2)
            p.put(disc & (d < .4), "grey", 5)
        tyre = disc & (d > radius - (.34 if p.view in (2, 6) else .42))
        p.put(tyre, "grey", np.where(p.z < radius, 8, 5) - 2 * dark)


def rods(p, xs, radius, y=3.75, cylinder=None):
    """Coupling rod along the wheels, and the connecting rod to the cylinder."""
    if p.flank == 0:
        return
    y = y * p.flank
    tone = 9 if p.lit != "dark" else 6
    if cylinder:
        p.wire([(xs[len(xs) // 2], y, radius - .5), (cylinder, y, radius + .5)], "grey", tone - 1)
    p.wire([(xs[0], y, radius - .5), (xs[-1], y, radius - .5)], "grey", tone, 2 if p.view in (2, 6) else 1)


def strap(p, at, where, ramp="cc", up=1.0):
    """A band round the boiler: one light line, two steps lighter than what is below it."""
    ring = p.seam(at, where & (np.abs(p.ny) < .8)) | p.upright(p.x, at, where & (np.abs(p.ny) >= .8))
    p.val[ring] = np.minimum(np.floor(p.val[ring]) + 1 + up, 6)


def rivets(p, where, coord, at, step=2):
    row = p.level(coord, at, where)
    p.add(row & (p.px % (step * 2) < 1), -1)


def fittings(p, who, parts):
    """Chimney, domes and valves: small round things, shaded by the way they face."""
    for k, (ramp, base) in enumerate(parts):
        here = p.who == who + k
        p.shade(here, ramp, base, 2.2, 1.4, .6)
        p.add(here & p.border(here, "b"), -1)


def cab_back(p, x0, z0, z1, half=3.7, lip=None):
    """The open back of a cab: black, with the backhead just showing."""
    back = p.on & (p.nx < -.6) & (p.x < x0 + 1)
    p.put(back & (np.abs(p.y) < half) & between(p.z, z0, z1), "grey", 0)
    head = back & (np.abs(p.y) < half - 1.3) & between(p.z, z0, z1 - 1.0)
    p.put(head, "grey", 1)
    p.put(p.border(head, "t"), "grey", 2)
    for y, z in ((-1.2, z1 - 1.9), (.9, z1 - 2.3), (0, z1 - 3.4)):
        dot = head & (np.hypot(p.y - y, p.z - z) < .4)
        p.put(dot, "grey", 5)


def lamps(p, who, y=2.6, z=3.1, r=.55):
    """Yellow lamps on the buffer beam, as at 1x. Same pixels for both, whatever the beam does."""
    if p.end != 1:
        return
    for q in (-1, 1):
        d = np.hypot(p.y - y * q, p.z - z)
        near = (p.who == who) & (p.nx > .5) & (p.x > 25)
        p.put(near & (d < r + .3), "grey", 0)
        p.put(near & (d < r), "yellow", 9)


def buffers(front=27.0, back=None, z=2.7):
    out = [cyl(0, (front + .25, 2.7, z), .6, .12), cyl(0, (front, 2.7, z), .3, .3)]
    if back is not None:
        out += [cyl(0, (back - .25, 2.7, z), .6, .12), cyl(0, (back, 2.7, z), .3, .3)]
    return mirror_y(union(*out))


def paint_buffers(p, who):
    here = p.who == who
    p.shade(here, "grey", 4, 2.5, 3, 1)


def jubilee(view):
    """Chaney Jubilee, also the SH 8P: blue boiler with straps, black smokebox, grey running plate over the wheels."""
    drivers, bogie = (8.3, 13.0, 17.7), (22.2, 25.2)
    boiler = cyl(0, (12.4, 0, 6.15), 2.8, 6.6)
    smoke = union(cyl(0, (21.6, 0, 6.05), 3.0, 3.0, .15), cyl(0, (24.7, 0, 6.05), 2.5, .25, .1))
    firebox = intersect(box(5.5, 9.4, -3.0, 3.0, 3, 6.4), box(0, 30, -9, 9, 0, 20))
    r = (.95 ** 2 + 16) / 1.9
    cab_roof = intersect(box(.4, 6.3, -4, 4, 7.4, 10, .12), cyl(0, (3, 0, 8.0 + .95 - r), r, 10), cut(box(-5, 20, -9, 9, 0, 20), cyl(0, (3, 0, 7.6 + .95 - r), r, 10)))
    cab = cut(box(1.6, 5.9, -3.85, 3.85, 2.6, 8.4, .05), box(-5, 5.4, -3.4, 3.4, 3.2, 12), intersect(cut(box(-9, 90, -9, 9, 0, 20), cyl(0, (3, 0, 7.75 + .95 - r), r, 40))))
    plate = union(box(6, 25.0, -4, 4, 4.15, 4.6), box(24.6, 26.9, -4, 4, 1.4, 3.75), box(24.6, 25.0, -3.9, 3.9, 3, 4.6), box(0, 1.8, -3.4, 3.4, 1.6, 5.6),
                  mirror_y(box(21.0, 24.4, 2.6, 3.9, 1.9, 3.7, .3)))
    frame = box(1, 26, -2.7, 2.7, .7, 4.3)
    chimney = union(cyl(2, (22.2, 0, 8.9), .95, 1.15, .1), cyl(2, (22.2, 0, 9.9), 1.15, .16, .05))
    dome1 = ellipsoid((15.6, 0, 8.6), (1.35, 1.25, 1.45))
    dome2 = ellipsoid((10.2, 0, 8.5), (1.2, 1.15, 1.0))
    p = Pen([boiler, smoke, cab, cab_roof, plate, frame, wheels(drivers, 1.9), wheels(bogie, 1.05), chimney, dome1, dome2,
             firebox, buffers(27.0, None, 1.95)], view)
    who = p.who
    body = who == 0
    rounded(p, body)
    rounded(p, who == 11)
    for at in (9.6, 12.4, 15.2, 18.0):
        strap(p, at, body)
    p.put(p.level(p.z, 6.3, body & (np.abs(p.ny) > .8)), "cc", 5 if p.lit != "dark" else 3)  # handrail
    rounded(p, who == 1, "grey", .66, dither=False)
    door = (who == 1) & (p.nx > .6)
    p.shade(door, "grey", 1.4, 1.2, 0)
    ring = np.hypot(p.y, p.z - 6.05)
    p.put(door & (np.abs(ring - 1.9) < .16), "grey", 4)
    p.put(door & (np.abs(p.z - 6.05) < .16) & (np.abs(p.y) < 1.7), "grey", 5)
    p.put(door & (ring < .35), "grey", 8)
    for at in (19.2, 23.6):
        p.put(p.seam(at, who == 1), "grey", 4)
    # Cab.
    roof = who == 3
    rounded(p, roof, "cc", .75, 1.6)
    p.put(roof & (p.nz < .5), "cc", p.side_tone("cc") + 1)
    p.add(p.seam(3.4, roof), -1)
    s = p.side_tone("cc")
    wall = (who == 2) & (np.abs(p.ny) > .7)
    p.put(who == 2, "cc", s)
    p.put(wall & (p.z < 3.0), "cc", max(s - 1, 0))
    front = (who == 2) & (p.nx > .6)
    p.shade(front, "cc", 2.6, 2.2)
    win = front & between(np.abs(p.y), 2.3, 3.5) & between(p.z, 6.2, 7.6)
    p.put(win, "glass", 3)
    p.put(win & p.border(win, "lb"), "glass", 1)
    side_window(p, wall, 2.5, 5.0, 5.6, 7.3, ("cc", max(s - 2, 0)))
    panel = wall & between(p.x, 2.2, 5.4) & between(p.z, 3.5, 4.9)
    p.add(panel & p.border(panel, "lt"), -1)
    p.add(panel & p.border(panel, "rb"), 1)
    p.put((who == 2) & (p.nx < -.6), "cc", max(s, 1))
    inside = (who == 2) & (p.nx < -.6) & (np.abs(p.y) < 3.4)
    p.put(inside, "grey", 0)
    p.put(inside & (np.abs(p.y) < 2.2) & (p.z < 7.0), "grey", 1)
    p.put((who == 2) & (p.nz > .6), "grey", 1)
    # Running plate, frames, tender coupling.
    board = who == 4
    p.shade(board, "grey", 3.2, 1.8, 1.6, .4)
    p.put(p.border(board & (p.nz > .6), "b") & (p.x > 5), "grey", 8 if p.lit != "dark" else 5)
    p.put(board & (p.x < 2), "grey", 0)
    p.put(board & (p.x < 2) & (np.abs(p.y) < 2) & (p.nx < -.6), "grey", 1)
    p.put(board & (p.x < 2) & (p.nz > .6), "grey", 2)
    p.put(who == 5, "grey", 0)
    p.put(board & (p.nx > .6) & (p.x > 25), "grey", 2)
    lamps(p, 4, z=3.05)
    paint_wheels(p, 6, drivers, 1.9)
    paint_wheels(p, 7, bogie, 1.05)
    fittings(p, 8, (("grey", 0.6), ("grey", 4.2), ("grey", 3.8)))
    p.put((who == 8) & (p.nz > .8) & (np.hypot(p.x - 22.2, p.y) < .75), "grey", 0)
    paint_buffers(p, 12)
    rods(p, drivers, 1.9, cylinder=21.5)
    p.own_wheels = True
    return p


def kirby_paul(view):
    """Kirby Paul: tank engine, blue all over, brass valves, light dome, black chimney."""
    drivers = (7.0, 11.8, 16.6, 21.4)
    boiler = cyl(0, (15.0, 0, 6.3), 2.6, 9.2)
    smoke = union(cyl(0, (23.7, 0, 6.2), 2.75, 1.5, .1), cyl(0, (25.2, 0, 6.2), 2.2, .25, .1))
    tanks = mirror_y(box(7.2, 21.8, 1.4, 4.0, 1.9, 7.3, .25))
    r = (.9 ** 2 + 16) / 1.8
    cab_roof = intersect(box(1.9, 7.4, -4, 4, 7.4, 10, .12), cyl(0, (4, 0, 8.0 + .9 - r), r, 10), cut(box(-5, 20, -9, 9, 0, 20), cyl(0, (4, 0, 7.55 + .9 - r), r, 10)))
    under_roof = cut(box(-9, 90, -9, 9, 0, 20), cyl(0, (4, 0, 7.75 + .9 - r), r, 40))
    cab = cut(box(2.0, 7.2, -3.95, 3.95, 1.9, 8.4, .05), box(2.4, 6.8, -3.5, 3.5, 2.4, 12), under_roof, mirror_y(box(2.6, 4.4, 1, 9, 2.4, 7.4)))
    cab = union(cab, box(2.5, 6.9, -.1, .1, 2.0, 7.6))
    bunker = cut(box(0, 2.3, -3.95, 3.95, 1.9, 7.0, .2), box(.5, 2.0, -3.4, 3.4, 5.9, 12))
    plate = union(box(0, 26.9, -4, 4, 1.7, 2.1), box(26.0, 27, -4, 4, 1.0, 3.5, .1), box(21.5, 26.5, -3.0, 3.0, 2, 4))
    frame = box(1, 26, -2.7, 2.7, .6, 2.2)
    chimney = union(cyl(2, (23.6, 0, 9.0), .9, 1.2, .1), cyl(2, (23.6, 0, 10.1), 1.1, .16, .05))
    dome = ellipsoid((14.6, 0, 8.4), (1.35, 1.3, 1.5))
    valves = mirror_y(union(cyl(2, (8.6, 1.35, 9.0), .42, 1.2, .1), ellipsoid((8.6, 1.35, 10.0), (.55, .55, .45))))
    p = Pen([boiler, smoke, cab, cab_roof, bunker, tanks, plate, frame, wheels(drivers, 1.35), chimney, dome, valves, buffers(27.1, -.05, 1.75)], view)
    who, s = p.who, p.side_tone("cc")
    rounded(p, who == 0)
    for at in (12.0, 17.4, 20.6):
        strap(p, at, who == 0)
    rounded(p, who == 1, "grey", .66, dither=False)
    door = (who == 1) & (p.nx > .6)
    p.shade(door, "grey", 1.6, 1.2, 0)
    ring = np.hypot(p.y, p.z - 6.2)
    p.put(door & (np.abs(ring - 1.75) < .16), "grey", 4)
    p.put(door & (np.abs(p.z - 6.2) < .16) & (np.abs(p.y) < 1.6), "grey", 5)
    p.put(door & (ring < .35), "grey", 8)
    # Tanks: flat side with a light edge on top, panel seams with rivets.
    tank = who == 5
    p.shade(tank, "cc", 3.2, 1.8, 1.2)
    side = tank & (np.abs(p.ny) > .8)
    p.put(side, "cc", s)
    i, j = p.count(side)
    p.add(side, upstream.reflections(view, i, j, j.max() + 1))
    p.put(p.border(side, "t"), "cc", s + 2)
    for at in (10.9, 14.6, 18.3):
        p.add(p.upright(p.x, at, side), -1)
        p.add(np.roll(p.upright(p.x, at, side), 1, 1), 1)
    p.put(p.level(p.z, 2.9, side), "cc", s + 1)
    for at in (9.0, 12.8, 16.5, 20.2):  # steps and lubricators, dark at 1x
        spot = side & between(p.x, at - .35, at + .4) & between(p.z, 3.2, 3.9)
        p.put(spot, "grey", 1)
        p.put(spot & p.border(spot, "t"), "grey", 5)
    p.put(side & (p.x > 21.2), "cc", s + 1)
    p.shade(tank & (p.nx > .7), "cc", 3, 2.2)
    # Cab and bunker.
    rounded(p, who == 3, "cc", .75, 1.4)
    p.put((who == 3) & (p.nz < .5), "cc", s + 1)
    p.add(p.seam(4.6, who == 3), -1)
    for k in (2, 4):
        p.shade(who == k, "cc", 2.8, 2.0, 1.0)
        p.put((who == k) & (np.abs(p.ny) > .8), "cc", s)
    wall = (who == 2) & (np.abs(p.ny) > .8)
    side_window(p, wall, 5.0, 6.7, 5.5, 7.2, ("cc", max(s - 2, 0)))
    inside = (who == 2) & (((np.abs(p.y) < 3.6) & (p.nx < .6)) | (p.nz > .5))
    p.put(inside, "grey", 0)
    p.put((who == 2) & (np.abs(p.y) < .3), "grey", 0)
    p.put(inside & (np.abs(p.y) < 2) & between(p.z, 2, 6), "grey", 1)
    door_edge = wall & (between(p.x, 2.2, 2.6) | between(p.x, 4.4, 4.75))
    p.put(door_edge, "grey", 9 if p.lit != "dark" else 6)
    bunk = (who == 4) & (np.abs(p.ny) > .8)
    p.put(p.border(who == 4, "t"), "cc", s + 1)
    p.put((who == 4) & (np.abs(p.y) < 3.45) & (p.x > .45) & (p.z < 6.95) & ~bunk, "grey", 0)
    back = (who == 4) & (p.nx < -.7)
    p.shade(back, "cc", 3.2, 2.2)
    p.add(back & p.level(p.z, 5.2, back), 1)
    p.add(back & p.level(p.z, 4.9, back), -1)
    front = (who == 2) & (p.nx > .6)
    p.shade(front, "cc", 2.6, 2.2)
    win = front & between(np.abs(p.y), 1.6, 3.2) & between(p.z, 7.0, 7.9)
    p.put(win, "glass", 3)
    p.put(win & p.border(win, "lb"), "glass", 1)
    board = who == 6
    p.shade(board, "grey", 1.6, 1.2, 2.2)
    lamps(p, 6, z=2.75)
    p.put(who == 7, "grey", 0)
    paint_wheels(p, 8, drivers, 1.35)
    fittings(p, 9, (("grey", .6), ("grey", 4.2), ("yellow", 3.8)))
    p.put((who == 9) & (p.nz > .8) & (np.hypot(p.x - 23.6, p.y) < .7), "grey", 0)
    paint_buffers(p, 12)
    rods(p, drivers, 1.35)
    p.own_wheels = True
    return p


def ginzu_a4(view):
    """Ginzu A4 for the six views upstream has not drawn, after its own E and W."""
    drivers, bogie, rear = (8.8, 13.4, 18.0), (22.4, 25.4), (2.9,)
    # The wedge front: the side profile curves down to the buffer beam.
    t = np.linspace(0, np.pi / 2, 9)
    top = [(20.4 + 6.2 * np.sin(a), 3.6 + 5.9 * np.cos(a)) for a in t]
    wedge = prism(1, [(5.4, 3.0), (5.4, 12), (20.4, 12)] + top + [(26.6, 3.0)], -9, 9)
    plan = prism(2, [(5, -4), (5, 4), (21.5, 4), (24.6, 3.3), (26.2, 2.0), (26.7, .8), (26.7, -.8), (26.2, -2.0), (24.6, -3.3), (21.5, -4)], -5, 20)
    casing = intersect(union(cyl(0, (16, 0, 6.05), 3.35, 12), box(5, 27, -2.9, 2.9, 3.0, 6)), wedge, plan)
    boardline = [(0, 2.35), (3.2, 2.7), (6.5, 3.7), (9.5, 4.25), (14, 4.5), (18, 4.2), (21, 3.9), (26.6, 3.7)]
    skirt = intersect(prism(1, boardline + [(26.6, 2.0), (21.2, 2.0), (20.8, 2.3), (5.4, 2.3), (5.2, 1.9), (0, 1.9)], -3.95, 3.95, .05),
                      prism(2, [(-1, -4), (-1, 4), (24.5, 4), (26.4, 3.4), (27, 2.4), (27, -2.4), (26.4, -3.4), (24.5, -4)], -5, 20))
    r = (1.0 ** 2 + 16) / 2.0
    cab_roof = intersect(box(-.9, 6.1, -4, 4, 7.2, 10, .12), cyl(0, (3, 0, 7.95 + 1.0 - r), r, 10), cut(box(-5, 20, -9, 9, 0, 20), cyl(0, (3, 0, 7.5 + 1.0 - r), r, 10)))
    under_roof = cut(box(-9, 90, -9, 9, 0, 20), cyl(0, (3, 0, 7.7 + 1.0 - r), r, 40))
    cab = cut(box(.4, 5.7, -3.95, 3.95, 1.9, 8.4, .05), box(-5, 5.2, -3.5, 3.5, 2.6, 12), under_roof)
    frame = union(box(.4, 26, -2.7, 2.7, .7, 3.3), box(25.8, 27, -3.4, 3.4, 1.4, 2.4))
    chimney = intersect(ellipsoid((22.0, 0, 8.9), (1.9, .9, 1.0)), box(0, 30, -9, 9, 5, 9.75))
    p = Pen([casing, skirt, cab, cab_roof, frame, wheels(drivers, 1.75), wheels(bogie, 1.0), wheels(rear, 1.0), chimney, buffers(27.1, None, 1.95)], view)
    who, s = p.who, p.side_tone("cc")
    body = who == 0
    rounded(p, body)
    face = body & (p.nx > .35)
    p.shade(face, "cc", 2.6, 2.0, 1.2)
    # Dark half below the pipe, light straps, handrail and pipe.
    straps = [9.6, 12.6, 15.6, 18.6, 21.6]
    low = body & (np.abs(p.ny) > .9) & (p.z < 6.0) & (p.x < 25)
    p.put(low, "cc", max(s - 2, 0))
    i, j = p.count(low)
    if low.any():
        soft = upstream.reflections(view, i, j + 1, 40)
        p.add(low & (soft > 0), 1)
    for at in straps:
        strap(p, at, body)
    side = body & (np.abs(p.ny) > .35) & (p.x > 6) & (p.x < 24.2)
    p.put(p.level(p.z, 7.35, side), "cc", min(s + 2, 6))
    p.put(side & between(p.z, 5.95, 6.4), "cc", s + 1)
    p.put(p.level(p.z, 5.95, side), "cc", max(s - 2, 0))
    for at in straps:
        gap = side & between(p.z, 5.95, 6.4) & (np.abs(p.x - at + .6) < .2)
        p.put(gap, "cc", max(s - 1, 0))
    # Black front, bounded by a curve on the side.
    curve = np.interp(p.z, [3.9, 4.6, 5.4, 6.4, 7.3, 8.1, 8.8, 9.6], [21.6, 23.6, 24.7, 25.0, 24.6, 23.4, 21.4, 20.2])
    nose = body & (p.x > curve)
    p.shade(nose, "grey", .7, 1.6, 1.2)
    rim = body & (p.x > curve) & (p.x < curve + (.35 if view in (2, 6) else .6))
    p.put(rim, "grey", 5 if p.lit != "dark" else 3)
    p.put(nose & (np.hypot(p.y, (p.z - 7.75)) < .5) & (p.nx > .2), "yellow", 9)
    if view in (3, 4, 5):
        for z in (6.4, 5.0):
            p.put(p.level(p.z, z, nose & (np.abs(p.y) < 2.4)), "grey", 3)
    p.shade(who == 8, "grey", 1.2, 1.8, 1.0)
    p.put((who == 8) & (p.nz > .85), "grey", 0)
    # Running board and valance.
    board = who == 1
    flat = board & (p.nz > .5)
    wall = board & (np.abs(p.ny) > .7)
    p.shade(board, "cc", 3.2, 2.0, 1.0)
    p.put(wall, "cc", s)
    p.put(p.border(wall, "t"), "cc", min(s + 3, 7) if p.lit != "dark" else 3)
    p.put(p.border(wall, "b"), "cc", max(s - 2, 0))
    for at in straps[:-1]:
        p.add(p.upright(p.x, at, wall), -1)
    dots = np.roll(p.border(wall, "t"), 2, 0) & wall
    p.add(dots & (p.px % 3 == 0), -2)
    p.put(flat, "cc", min(s + 1, 5))
    # Cab with upstream's black roof.
    roof = who == 3
    rounded(p, roof, "grey", .62)
    p.put(p.border(roof & (np.abs(p.ny) > .3), "b"), "grey", 6 if p.lit != "dark" else 4)
    p.put(p.seam(5.2, roof), "grey", 0)
    cabw = (who == 2) & (np.abs(p.ny) > .8)
    p.put(who == 2, "cc", s)
    for a in (1.1, 3.2):
        side_window(p, cabw, a, a + 1.5, 5.3, 7.3, ("cc", max(s - 1, 0)))
    p.put(p.level(p.z, 4.95, cabw & between(p.x, 1.0, 4.9)), "grey", 12 if p.lit != "dark" else 9)
    p.put(cabw & (p.z < 2.4), "cc", max(s - 1, 0))
    front = (who == 2) & (p.nx > .6)
    p.shade(front, "cc", 2.6, 2.2)
    win = front & between(np.abs(p.y), 2.9, 3.7) & between(p.z, 5.8, 7.4)
    p.put(win, "glass", 5)
    inside = (who == 2) & (p.nx < -.6)
    p.put(inside, "cc", s)
    p.put(inside & (np.abs(p.y) < 3.5), "grey", 0)
    p.put(inside & (np.abs(p.y) < 2.2) & (p.z < 6.6), "grey", 1)
    p.put(inside & (np.hypot(p.y, p.z - 5) < .6), "grey", 4)
    p.put((who == 2) & (p.nz > .6), "grey", 1)
    p.put(who == 4, "grey", 0)
    p.put((who == 4) & (p.nx < -.6), "grey", 1)
    lamps(p, 1, z=3.1)
    paint_wheels(p, 5, drivers, 1.75, "red")
    paint_wheels(p, 6, bogie, 1.0)
    paint_wheels(p, 7, rear, 1.0)
    paint_buffers(p, 9)
    rods(p, drivers, 1.75, cylinder=20.6)
    p.own_wheels = True
    return p


STEAM = {("rail", 0): jubilee, ("rail", 1): ginzu_a4, ("rail", 2): kirby_paul}
