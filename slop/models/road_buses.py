"""Buses for spritekit, three generations. Measured on the 1x sheet only: upstream has no 4x bus.

x 0 is the tail; the road is z 0. Six side windows, 4 pixels apart, and a metal luggage locker between the axles.
"""
import numpy as np
from spritekit import Part, box, cut, cyl, ellipsoid, intersect, mirror_y, prism, smooth_union, solid, union
from road_lorries import R, Canvas, between, chassis, line, rear_bumper, wheel

W = 4.0
AXLES = {1: (6.5, 24.4), 2: (6.5, 23.5), 3: (6.5, 22.6)}
LOCKER = {1: (10, 22), 2: (9, 21), 3: (9, 20)}
# Rise of the roof from its edges to the middle: barely curved, less and less over the years.
RISE = {1: .95, 2: .75, 3: .4}
LENGTH = {1: 28, 2: 27, 3: 28}


def camber(gen, edge=8.15):
    rise = RISE[gen]
    radius = (W * W + rise * rise) / (2 * rise)
    return cyl(0, (14, 0, edge + rise - radius), radius, 16)


def lamp_sides(shape, view):
    """Headlights: none from behind, only the near one from the side."""
    near = {2: 1, 6: -1}.get(view)
    return mirror_y(shape) if near is None else intersect(mirror_y(shape), lambda p: -near * p[:, 1])


def tail_lights(gen):
    def paint(p, n, view):
        y, z = np.abs(p[:, 1]), p[:, 2]
        c = Canvas(p, "red", 2.4)
        c.put(z > 2.35, "grey", 1)
        c.draw(line(z, 2.35, .1), "grey", 0)
        c.draw((n[:, 0] < -.5) & between(z, 1.55, 1.95) & (y > 3.5), "red", 4)
        return c.out()
    shapes = [box(-.06, .5, 3.3, 4.03, 1.35, 3.2)]
    if gen == 3:
        def inner(p, n, view):
            c = Canvas(p, "red", 4)
            c.draw(line(p[:, 2], 2.05, .12), "red", 5)
            return c.out()
        return [Part(mirror_y(shapes[0]), paint, .2), Part(mirror_y(box(-.1, .4, 2.35, 3.2, 1.45, 2.3)), inner, .2)]
    return [Part(mirror_y(shapes[0]), paint, .2)]


def side_paint(c, gen, x, y, z, n, view):
    """What all three share on their flanks, tail and roof."""
    flank, back, roof = np.abs(n[:, 1]) > .6, n[:, 0] < -.6, n[:, 2] > .6
    ay = np.abs(y)
    rear, front = AXLES[gen]
    lo, hi = LOCKER[gen]
    c.add(flank & (z < 2.45), -1.0)
    # Gutter with its shadow, belt line under the windows.
    c.mark(flank & line(z, 8.0, .13), 1)
    c.mark(flank & line(z, 7.74, .12), -1)
    top, low = {1: (7.4, 5.45), 2: (7.5, 4.7), 3: (7.55, 4.7)}[gen]
    if gen < 3:
        for k in range(6):
            a, b = 1.0 + 4 * k, 4.0 + 4 * k
            fr = flank & between(x, a, b) & between(z, low, top)
            win = flank & between(x, a + .24, b - .24) & between(z, low + .24, top - .24)
            c.put(win, "glass", 1.1 + (x - a) * .45 + (low + 1 - z) * .35 * (gen == 2))
            c.draw(fr & ~win, "cc", 1)
            c.draw(flank & between(x, a + .24, b) & line(z, low + .1, .13), "glass", 5)  # light sill
            if gen == 2:  # sliding top light
                c.draw(win & line(z, 6.75, .1), "glass", 0)
        c.mark(flank & (x < 24.6) & line(z, low - .3, .13), 1)
    else:
        band = (flank & (x > .95)) & between(z, low, top)
        k = np.floor((x - .5) / 4)
        c.put(band, "glass", 1.4 + .5 * np.array([0, 2.4, 1.2, 1.6, .4, 1.4, 2.6, 2.6])[np.clip(k, 0, 7).astype(int)] + ((x + z) % 4 > 2.4) * .8)
        c.draw(band & (line(z, top - .1, .12) | line(x, 1.05, .1)), "glass", 0)
        for k in range(1, 7):
            c.draw(band & line(x, 4 * k + .5, .3), "grey", 2 if view not in (3, 5) else 1)
            c.draw(band & line(x, 4 * k + .85, .1), "grey", 1)
        c.draw(flank & (x > .95) & line(z, low + .02, .12), "cc", 1)
        c.mark(flank & line(z, low - .28, .13), 1)
    # Locker: pressed metal doors with dark gaps, lighter upper edge.
    door = flank & between(x, lo, hi) & between(z, 2.45, 4.35)
    c.put(door, "grey", 7.0)
    c.draw(flank & between(x, lo, hi) & (line(z, 2.45, .11) | line(z, 4.4, .11)), "cc", 1)
    c.mark(door & line(z, 4.12, .13), 2)
    c.mark(door & line(z, 2.72, .13), -2)
    for k in range(4):
        at = lo + (hi - lo) * k / 4
        c.mark(door & line(x, at + .12, .12), -3)
        c.mark(door & line(x, at + .37, .12), 2)
        if view in (2, 6):
            c.draw(door & between(x, at + 1.2, at + 1.75) & line(z, 3.4, .11), "grey", 3)
    # Sill and wheel arches.
    c.mark(flank & line(z, 2.2, .12) & ~between(x, lo, hi), -1)
    for ax in (rear, front):
        d = np.hypot(x - ax, z - 1.75)
        c.mark(flank & (np.abs(d - 2.25) < .14), 1)
        c.put((d < 2.12) & (ay < 3.95) & ~back & (z < 4), "grey", .6)
    # Tail.
    if gen == 1:
        fr = back & between(ay, .85, 3.25) & between(z, 5.0, 7.1)
        win = back & between(ay, 1.1, 3.0) & between(z, 5.25, 6.85)
    else:
        z0 = 4.9 if gen == 2 else 4.2
        fr = back & (ay < 3.3) & between(z, z0, 7.1)
        win = back & (ay < 3.05) & between(z, z0 + .25, 6.85)
    shade = {0: y, 1: y, 7: -y}.get(view, y) * .45
    c.put(win, "glass", 2.4 + shade * (.8 if gen < 3 else 1.1))
    c.draw(fr & ~win, "cc", 1)
    c.draw(fr & (z < 5) & (z < {1: 5.25, 2: 5.15, 3: 4.45}[gen]) & (ay < 3), "glass", 5)
    c.mark(back & line(z, 7.75, .13), -1)
    c.mark(back & line(z, 4.6 if gen < 3 else 3.9, .13) & (ay < 3.7), 1)
    c.mark(back & line(z, 4.3 if gen < 3 else 3.6, .13) & (ay < 3.7), -1)
    if gen < 3:
        c.mark(back & (ay < 3.2) & line(z, 3.3, .12), -1)
    else:
        for q in (2.85, 3.2):
            c.mark(back & (ay < 2.0) & line(z, q, .1), -1)
    # Roof: bands along the vehicle, lightest near the edge on the right of the screen. Seams across, a hatch.
    s = y if view in (0, 1, 2, 7) else -y
    c.add(roof, np.interp(s, [-4, -2.5, 0, 2, 2.9, 3.3, 4], [-1.6, -1.0, .1, 1.1, 1.4, .6, .3]))
    end = {1: 24.2, 2: 25.0, 3: 27.0}[gen]
    c.mark(roof & (line(x, .75, .13) | line(x, end - .5, .13)), 1)
    if gen == 1:
        for k in range(1, 6):
            c.mark(roof & line(x, 4.5 * k - .6, .1), -1)
    if gen > 1:
        for at in (7.0, 17.0):
            inside = roof & between(x, at, at + 2.6) & (ay < 1.3)
            c.mark(inside & (line(x, at + .1, .13) | line(ay, 1.2, .12)), -1)
            c.mark(inside & line(x, at + 2.5, .13), 1)
    return flank, back, roof


def shine(y, view):
    return y * {3: -1, 4: -1, 5: -1}.get(view, 0)  # to the right of the screen


def windscreen(c, win, frame, y, z, view, z0, base):
    band = shine(y, view) + (z - z0) * .7
    c.put(win, "glass", base + (.5 if view == 5 else 0) + .42 * band + 1.0 * (between(band, .2, 1.5) | between(band, 2.3, 2.9)))
    c.draw(frame & ~win, "cc", 1)


def bus_first(view):
    """1930s: rounded, with a short bonnet, a wide grille and yellow headlights."""
    side = prism(1, [(0, 1.35), (0, 8.4), (.7, 9.5), (23.6, 9.5), (24.5, 8.9), (25.0, 6.6), (25.3, 1.5)], -W, W, .5)
    hood = prism(1, [(23.5, 1.6), (23.5, 6.7), (26.0, 6.4), (27.3, 5.7), (27.6, 1.6)], -3.0, 3.0, .8)
    shape = smooth_union(1.0, intersect(side, camber(1)), hood)
    ax = AXLES[1]
    shape = cut(shape, mirror_y(union(*[cyl(1, (a, 3.6, 1.75), 2.05, 1.1) for a in ax])))
    fender = cut(union(cyl(1, (ax[1], 3.1, 1.8), 2.6, 1.0, .35), box(25, 27.4, 2.4, 4.0, 2.0, 3.3, .5)),
                 cyl(1, (ax[1], 3.8, 1.8), 2.05, 1.3), box(-5, 40, -9, 9, -3, 1.3))

    def paint(p, n, view):
        x, y, z = p.T
        ay = np.abs(y)
        c = Canvas(p, "cc", 3.1)
        side_paint(c, 1, x, y, z, n, view)
        front = (n[:, 0] > .45) & (x > 23.5)
        fr = front & (ay < 3.4) & between(z, 6.3, 8.2)
        win = front & between(ay, .2, 3.15) & between(z, 6.55, 7.95)
        windscreen(c, win, fr, y, z, view, 7.2, 3.2)
        flank = np.abs(n[:, 1]) > .6
        louvre = flank & between(x, 25.2, 26.6) & between(z, 4.0, 5.2)
        for q in (4.2, 4.6, 5.0):
            c.mark(louvre & line(z, q, .1), -1)
        c.mark((n[:, 2] > .5) & (x > 25) & line(ay, .12, .12), 1)
        return c.out()

    def grille(p, n, view):
        ay = np.abs(p[:, 1])
        c = Canvas(p, "grey", 9)
        ahead = (n[:, 0] > .5) & (ay < 1.85) & between(p[:, 2], 1.7, 5.7 - .22 * ay ** 2)
        c.put(ahead, "grey", 7)
        c.put(ahead & (np.cos(p[:, 1] * 2 * np.pi / .75) < -.1), "grey", 1.2)
        c.draw(ahead & (ay < .13), "grey", 11)
        c.put(n[:, 2] > .5, "grey", 5)
        return c.out()

    def lamp(p, n, view):
        c = Canvas(p, "grey", 4)
        c.put(n[:, 0] > .3, "yellow", 4.2)
        c.draw((n[:, 0] > .3) & (np.hypot(np.abs(p[:, 1]) - 2.85, p[:, 2] - 4.3) < .25), "yellow", 5)
        return c.out()
    arc = cut(cyl(1, (ax[0], 3.95, 1.8), 2.5, .3, .1), cyl(1, (ax[0], 3.6, 1.8), 2.05, 2), box(-5, 40, -9, 9, -3, 1.4))
    return [Part(shape, paint), Part(mirror_y(union(fender, arc)), solid("cc", 4.2)),
            Part(intersect(prism(1, [(26.6, 1.3), (26.6, 6.1), (27.5, 5.8), (27.9, 1.3)], -2.15, 2.15, .2), cyl(0, (28, 0, 3.4), 2.85, 3)), grille, .3),
            Part(box(27.4, 27.95, -3.95, 3.95, 1.1, 1.75, .15), solid("grey", 6), .4)] + (
        [Part(lamp_sides(ellipsoid((27.1, 2.85, 4.3), (.6, .72, .72)), view), lamp, .2, .3)] if view not in (0, 1, 7) else [])


def near_only(part, view):
    near = {2: 1, 6: -1}.get(view)
    if near:
        part.sdf = intersect(part.sdf, lambda p: 2.4 - near * p[:, 1])
    return part


def lamps_and_bumper(x, gen, view):
    def bumper(p, n, view):
        y, z = p[:, 1], p[:, 2]
        c = Canvas(p, "grey", 1.4)
        if gen == 2:
            c.draw((n[:, 0] > .4) & (np.abs(y) < 1.1) & between(z, 1.05, 1.5), "grey", 6)
        c.mark(line(z, 1.98 if gen == 2 else 1.75, .13), 3)
        return c.out()

    def lamp(p, n, view):
        ay, z = np.abs(p[:, 1]), p[:, 2]
        c = Canvas(p, "grey", 4)
        if gen == 2:
            r = np.hypot(ay - 3.4, z - 1.75)
            c.put((n[:, 0] > .3) & (r < .62), "grey", 12.6)
            c.draw((n[:, 0] > .3) & (r < .25), "grey", 14)
        else:
            c = Canvas(p, "yellow", 5)
            c.put(ay < 2.95, "grey", 12)
            c.draw(line(ay, 2.95, .1), "grey", 3)
            c.draw((ay > 3.1) & between(z, 1.95, 2.35), "yellow", 5)
        return c.out()
    if gen == 2:
        front = [Part(union(box(x - .5, x + .4, -W, W, .85, 2.1, .15), mirror_y(box(x - 1.6, x + .3, 3.35, 4.05, .85, 2.1, .15))), bumper, .3, .1)]
        front[0] = near_only(front[0], view)
        return front + ([Part(mirror_y(box(x, x + .55, 2.7, 4.0, 1.15, 2.35, .12)), lamp, 0, .3)] if view in (3, 4, 5) else [])
    front = [Part(union(box(x - .6, x + .1, -W, W, .7, 1.85, .15), mirror_y(box(x - 1.8, x + .05, 3.35, 4.05, .7, 1.5, .15))), bumper, .3, .1)]
    front[0] = near_only(front[0], view)
    return front + ([Part(lamp_sides(box(x - .7, x + .16, 2.1, 4.05, 1.6, 2.6, .12), view), lamp, 0, .3)] if view not in (0, 1, 7) else [])


def bus_second(view):
    """1960s: flat front with a raked wrap-round windscreen, white headlights in a dark bumper."""
    side = prism(1, [(0, 1.35), (0, 8.4), (.5, 9.4), (24.2, 9.4), (25.0, 9.0), (26.5, 4.6), (26.6, 1.5)], -W, W, .4)
    plan = prism(2, [(0, -W), (25.8, -W), (26.6, -3.0), (26.6, 3.0), (25.8, W), (0, W)], 0, 12, .2)
    shape = cut(intersect(side, plan, camber(2)), mirror_y(union(*[cyl(1, (a, 3.6, 1.75), 2.05, 1.1) for a in AXLES[2]])))

    def paint(p, n, view):
        x, y, z = p.T
        ay = np.abs(y)
        c = Canvas(p, "cc", 3.1)
        side_paint(c, 2, x, y, z, n, view)
        front = (n[:, 0] > .3) & (x > 24.3)
        fr = front & (ay < 3.85) & between(z, 4.45, 8.1)
        win = front & (ay < 3.75) & between(z, 4.7, 7.9)
        windscreen(c, win, fr, y, z, view, 6.1, 2.6)
        c.draw(win & (ay < .12), "glass", 1)  # two panes
        c.mark(front & line(z, 8.3, .15), 1)
        c.mark(front & line(z, 4.25, .13), 1)
        c.mark(front & (ay < 2.4) & line(z, 3.0, .12), -1)
        c.mark(front & (ay < 2.4) & line(z, 2.75, .12), 1)
        return c.out()
    return [Part(shape, paint)] + lamps_and_bumper(26.6, 2, view)


def bus_third(view):
    """1990s: square, one dark glass band with black posts, tall windscreen, pale yellow lamps."""
    side = prism(1, [(0, 1.3), (0, 8.7), (.5, 9.4), (26.9, 9.4), (27.7, 8.8), (27.9, 4.6), (27.9, 1.3)], -W, W, .3)
    plan = prism(2, [(0, -W), (27.4, -W), (28, -3.1), (28, 3.1), (27.4, W), (0, W)], 0, 12, .2)
    shape = cut(intersect(side, plan, camber(3)), mirror_y(union(*[cyl(1, (a, 3.6, 1.75), 2.05, 1.1) for a in AXLES[3]])))

    def paint(p, n, view):
        x, y, z = p.T
        ay = np.abs(y)
        c = Canvas(p, "cc", 3.1)
        side_paint(c, 3, x, y, z, n, view)
        front = (n[:, 0] > .3) & (x > 26.6)
        win = front & between(z, 3.0, 6.9)
        windscreen(c, win, front & between(z, 2.75, 3.0), y, z, view, 5.2, 2.4)
        c.put(front & between(z, 6.9, 8.0), "grey", 1.6)  # blind above the windscreen
        c.draw(front & line(z, 6.9, .11), "grey", 0)
        c.mark(front & line(z, 7.9, .1), 1)
        c.draw(front & line(ay, 3.6, .1) & between(z, 3, 8), "grey", 0)
        return c.out()
    return [Part(shape, paint)] + lamps_and_bumper(27.9, 3, view)


def bus(gen, view):
    body = {1: bus_first, 2: bus_second, 3: bus_third}[gen](view)
    axles = AXLES[gen]
    return body + ([wheel(a, view) for a in axles] if view in (0, 4) else []) + [chassis(24), near_only(rear_bumper(), view)] + (tail_lights(gen) if view not in (3, 4, 5) else [])
