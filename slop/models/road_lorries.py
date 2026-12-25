"""Lorries for spritekit: shared chassis and bodies, first and second generation cabs.

Measured on the 1x sheets only. x 0 is the tail, 28 the first generation bumper; the road is z 0.
"""
import numpy as np
from spritekit import (Part, RAMP_IDS, box, cut, cyl, ellipsoid, intersect, mirror_y, prism, smooth_union,
                       solid, union, value_noise)

R = {k: i for i, k in enumerate(RAMP_IDS)}


class Canvas:
    """Paint helper: start with one ramp and value, then paint regions over it."""

    def __init__(self, p, ramp, value):
        self.ramp = np.full(len(p), R[ramp])
        self.value = np.zeros(len(p)) + value
        self.lines = np.zeros(len(p))
        self.ink = np.full((len(p), 2), -1.0)

    def put(self, where, ramp, value):
        self.ramp = np.where(where, R[ramp], self.ramp)
        self.value = np.where(where, value, self.value)

    def add(self, where, delta):
        self.value = self.value + np.where(where, delta, 0)

    def mark(self, where, delta):
        """A crisp line, this many steps lighter or darker than the surface under it."""
        self.lines = np.where(where, delta, self.lines)

    def draw(self, where, ramp, value):
        """A crisp line in a colour of its own."""
        self.ink[where] = (R[ramp], value)

    def out(self):
        return self.ramp, self.value, self.lines, self.ink


def between(a, lo, hi):
    return (a >= lo) & (a <= hi)


def line(a, at, width=.16):
    return np.abs(a - at) < width


# --- wheels and chassis ---
def wheel(x, view=2, y=3.45, half=.6):
    # Upstream draws wheels taller in the diagonal views, where heights are squashed.
    radius = 2.05 if view % 2 else 1.75

    def paint(p, n, view):
        d = np.hypot(p[:, 0] - x, p[:, 2] - radius)
        side = np.abs(n[:, 1]) > .5
        c = Canvas(p, "grey", 1.0)
        c.put(side & (d < radius * .66), "grey", 13.2 - 2.6 * d)
        c.put(side & (d < radius * .2), "grey", 13.5)
        return c.out()
    return Part(mirror_y(cyl(1, (x, y, radius), radius, half, .22)), paint, .3, .15)


def wells(*xs):
    return mirror_y(union(*[cyl(1, (x, 4.6, 1.85), 2.1, 1.0) for x in xs]))


def chassis(x1=22.0):
    rails = union(mirror_y(box(.4, x1, 1.6, 3.4, 1.0, 1.9)), box(.2, x1, -2.6, 2.6, 1.1, 2.2))
    return Part(rails, solid("grey", 1.2), .5)


def rear_bumper():
    def paint(p, n, view):
        c = Canvas(p, "grey", 2.5)
        c.put(np.abs(p[:, 1]) < 1.0, "grey", 6)
        return c.out()
    return Part(box(-.25, .3, -3.9, 3.9, .75, 1.15), paint, .3)


def tail_lights(z=2.4):
    return Part(mirror_y(box(-.12, .5, 3.35, 4.08, z - .65, z + .65)), lambda p, n, v: (np.full(len(p), R["red"]), 1.5 + (p[:, 2] < z) * 1.6), .3)


# --- bodies ---
def coal_box(rounded_fenders=True):
    L, W, top, low, wall = 21.0, 4.0, 7.0, 1.7, .45
    shell = cut(box(0, L, -W, W, low, top, .08), box(wall, L - wall, -W + wall, W - wall, 3.6, top + 3), wells(6.5, 10.5))
    ribs = mirror_y(union(*[box(x - .2, x + .2, W - .1, W + .14, low, top - .3) for x in (3.2, 9.6, 17.6, 20.7)]))
    tail_ribs = mirror_y(union(*[box(-.14, .1, y - .18, y + .18, low + .4, top - .3) for y in (1.25, 2.9)]))

    def paint(p, n, view):
        x, y, z = p.T
        inside = (np.abs(y) < W - .1) & (x > .1) & (x < L - .1) & (z < top - .06)
        c = Canvas(p, "grey", 2.1 + (z - low) * .75)
        stain = value_noise(p, (.55, .55, 4), 5)
        c.add(~inside, .7 * stain)
        c.put(inside, "grey", 3.4 + .9 * value_noise(p, (2.2, 2.2, 3), 9))
        c.put(inside & (n[:, 2] > .7), "grey", .3 + .8 * value_noise(p, (2, 2, 2), 11))
        c.put((z > top - .55) & (~inside | (z > top - .1)), "grey", 8.2)
        # Side doors: one pressed panel between the ribs.
        outer = np.abs(y) > W - .1
        edge = outer & between(x, 10.7, 16.6) & between(z, 2.6, 5.9)
        c.add(edge & (line(x, 10.8) | line(x, 16.5) | line(z, 5.8) | line(z, 2.7)), -1.7)
        tail = (x < .1) & ~inside
        c.add(tail, .5)
        return c.out()

    def rib_paint(p, n, view):
        c = Canvas(p, "grey", 4.6 + (p[:, 2] - low) * .7)
        return c.out()

    def panel_paint(p, n, view):
        return Canvas(p, "cc", 1.9 + (p[:, 2] - 2.4) * .55 + (p[:, 0] - 4) * .16).out()
    parts = [Part(shell, paint), Part(union(ribs, tail_ribs), rib_paint, .5),
             Part(cut(mirror_y(box(4.0, 9.2, W - .1, W + .1, 2.4, 6.2)), wells(6.5, 10.5)), panel_paint)]
    if rounded_fenders:
        arcs = [cut(cyl(1, (x, 4.05, 1.8), 2.55, .33, .1), cyl(1, (x, 3.6, 1.8), 2.05, 2), box(-5, 40, -9, 9, -3, 1.5)) for x in (6.5, 10.5)]
        arcs.append(box(6.5, 10.5, 3.75, 4.35, 3.9, 4.3, .1))
        parts.append(Part(mirror_y(union(*arcs)), solid("cc", 4.3)))
    return parts


def mail_body():
    L, W = 21.0, 3.9
    side = cut(box(0, L, -W, W, 1.7, 7.0, .25), wells(7.4))
    roof = intersect(cyl(0, (L / 2, 0, 3.4), 5.3, L / 2, .5), box(-1, L + 1, -W - .1, W + .1, 6.7, 12, .1))

    def paint(p, n, view):
        x, y, z = p.T
        c = Canvas(p, "cc", 1.9 + (z - 1.7) * .36)
        flank = np.abs(n[:, 1]) > .5
        c.add(flank & (line(z, 5.9) | line(z, 2.5)), -.8)
        c.put(flank & between(x, 9.6, 14.6) & between(z, 1.9, 6.4), "grey", 6.2)
        c.put(flank & between(x, 10.4, 13.8) & (z < 6.1), "grey", .3)
        win = flank & between(x, .9, 3.1) & between(z, 3.8, 5.6)
        c.put(win, "glass", 3)
        c.add(win & (line(x, 1) | line(x, 3) | line(z, 3.9) | line(z, 5.5)), 2)
        c.add((x < .1) & (line(y, 0, .1) | line(np.abs(y), 2, .1)), .7)
        return c.out()

    def roof_paint(p, n, view):
        return Canvas(p, "grey", .3 + .9 * value_noise(p, (.4, 3, 3), 3)).out()
    arc = cut(cyl(1, (7.4, 3.7, 1.8), 2.55, .5, .15), cyl(1, (7.4, 3.5, 1.8), 2.05, 2), box(-5, 40, -9, 9, -3, 1.4))
    return [Part(side, paint), Part(roof, roof_paint), Part(mirror_y(arc), solid("cc", 4.2))]


def oil_body():
    z0, rad = 5.5, 3.55
    tank = lambda p: cyl(0, (10.2, 0, z0), rad, 9.7, 2.6)(p)
    bands = union(*[cyl(0, (x, 0, z0), rad + .13, .2, .1) for x in (4.0, 7.2, 13.0, 16.2)])
    hatch = cut(cyl(2, (10.1, 0, z0 + rad + .3), 1.5, .8, .15), cyl(2, (10.1, 0, z0 + rad + 1), 1.05, .7))

    def paint(p, n, view):
        x, y, z = p.T
        c = Canvas(p, "cc", 2.4 + (z - z0) * .3)
        c.put(between(x, 7.3, 12.9), "grey", 4.0 + (z - z0) * .3)
        return c.out()

    def band(p, n, view):
        c = Canvas(p, "cc", 3.2)
        c.put(between(p[:, 0], 6.9, 13.3), "grey", 5.5)
        return c.out()

    def hatch_paint(p, n, view):
        c = Canvas(p, "grey", 5.5)
        c.put((np.hypot(p[:, 0] - 10.1, p[:, 1]) < 1.1) & (p[:, 2] < z0 + rad + 1), "grey", .3)
        return c.out()
    arc = cut(cyl(1, (6.4, 3.4, 1.75), 2.5, .8, .15), cyl(1, (6.4, 3.4, 1.75), 2.0, 2), box(-5, 40, -9, 9, -3, 1.4))
    deck = Part(box(0, 21, -3.8, 3.8, 1.5, 2.2), solid("grey", 1.8), .5)
    return [Part(tank, paint), Part(bands, band), Part(hatch, hatch_paint), Part(mirror_y(arc), solid("cc", 4.3)), deck]


# --- cabs ---
def glass(c, where, u, v, frame, base=2.6, hatch=.9):
    """Window with a light frame inside it and diagonal reflections."""
    streak = np.sin((u * 1.0 + v * 1.0) * 5.2) + .8 * np.sin((u + v) * 2.1 + 1)
    c.put(where, "glass", base + hatch * streak)
    c.put(frame, "cc", 1.2)


def cab_first():
    """Bonneted 1930s cab: rounded roof, grey grille, separate round headlights."""
    side = prism(1, [(21.3, 1.8), (21.3, 9.5), (22, 10.2), (23.7, 10.2), (24.5, 9.5), (25.3, 6.3), (25.5, 1.8)], -3.8, 3.8, .55)
    dome = ellipsoid((23.3, 0, 3), (7, 5.2, 7.6))
    hood = prism(1, [(24.6, 1.8), (24.6, 6.6), (26.4, 6.4), (27.5, 5.6), (27.7, 1.8)], -2.3, 2.3, .6)
    shape = cut(smooth_union(1.2, intersect(side, dome), hood), wells(23.6))
    fender = cut(union(cyl(1, (23.6, 3.1, 1.8), 2.55, 1.0, .35), box(24, 27.5, 2, 3.9, 2.2, 3.4, .5)), cyl(1, (23.6, 3.8, 1.8), 2.05, 1.2), box(-5, 40, -9, 9, -3, 1.2))

    def paint(p, n, view):
        x, y, z = p.T
        c = Canvas(p, "cc", 2.9)
        flank = np.abs(n[:, 1]) > .6
        fr = flank & between(x, 22.2, 25.0 - (z - 4.6) * .3) & between(z, 4.4, 6.9)
        win = flank & between(x, 22.5, 24.7 - (z - 4.6) * .3) & between(z, 4.7, 6.6)
        glass(c, win, x, z, fr & ~win)
        c.add(flank & (line(x, 21.9, .1) | line(x, 25.1, .1)) & between(z, 2, 7), -1)
        c.add(flank & between(x, 22.2, 22.9) & line(z, 3.9, .14), 2)
        front = (n[:, 0] > .45) & (x > 23.6)
        fr = front & (np.abs(y) < 3.3) & between(z, 6.4, 8.7)
        win = front & between(np.abs(y), .22, 3.0) & between(z, 6.7, 8.4)
        glass(c, win, y, z, fr & ~win)
        back = n[:, 0] < -.6
        c.put(back & between(np.abs(y), 1.2, 2.9) & between(z, 7.4, 8.7), "glass", 1.5)
        return c.out()

    def grille(p, n, view):
        c = Canvas(p, "grey", 9)
        c.put((np.cos(p[:, 1] * 2 * np.pi / .72) < -.1) & (n[:, 0] > .5) & (np.abs(p[:, 1]) < 1.45) & between(p[:, 2], 1.5, 5.1), "grey", 1)
        return c.out()

    def lamp(p, n, view):
        c = Canvas(p, "grey", 4)
        c.put(n[:, 0] > .3, "yellow", 4.2)
        return c.out()
    return [Part(shape, paint), Part(mirror_y(fender), solid("cc", 3.6)),
            Part(intersect(prism(1, [(26.8, 1.2), (26.8, 5.7), (27.6, 5.4), (27.9, 1.2)], -1.75, 1.75, .2), cyl(0, (28, 0, 3.7), 2.6, 3)), grille, .3),
            Part(mirror_y(ellipsoid((27.0, 2.75, 4.2), (.55, .75, .75))), lamp, .2),
            Part(box(27.6, 28.0, -3.8, 3.8, 1.2, 1.9, .15), solid("grey", 7), .4)]


def cab_second(view=2, wheels=True):
    """1960s cab over the engine: flat front, big raked windscreen, white headlights in a dark bumper."""
    side = prism(1, [(21.4, 1.7), (21.4, 8.1), (22.0, 8.55), (25.1, 8.6), (25.8, 8.1), (27.0, 4.9), (27.1, 1.7)], -3.95, 3.95, .4)
    plan = prism(2, [(21.4, -3.95), (26.4, -3.95), (27.15, -3.0), (27.15, 3.0), (26.4, 3.95), (21.4, 3.95)], 1, 12, .2)
    camber = cyl(0, (24, 0, -8.6), 17.35, 9)  # slightly domed roof
    ax = 23.8 if view in (2, 6) else 23.5  # wheel centre
    arch = mirror_y(cyl(1, (ax, 3.6, 1.75), 2.05, 1.1))
    shape = cut(intersect(side, plan, camber), arch)

    def paint(p, n, view):
        x, y, z = p.T
        ay = np.abs(y)
        flank, front, back = np.abs(n[:, 1]) > .6, (n[:, 0] > .3) & (x > 24.9), n[:, 0] < -.6
        roof = n[:, 2] > .75
        c = Canvas(p, "cc", 3.1)
        c.add(~roof & (z < 4.3), -.9)
        # Sides: gutter with its shadow, door, window, belt line all round.
        c.mark(flank & line(z, 7.95, .13), 2)
        c.mark(flank & line(z, 7.7, .12), -1)
        c.mark(flank & (line(x, 22.0, .12) | line(x, 25.6, .12)) & between(z, 2.4, 7.6), -1)
        c.mark(flank & line(x, 21.6, .14) & (z < 7.7), 1)
        right = 25.0 - np.clip(z - 6.4, 0, 9) * .3
        fr = flank & between(x, 22.42, right + .18) & between(z, 5.06, 7.42)
        win = flank & between(x, 22.6, right) & between(z, 5.25, 7.25)
        c.put(win, "glass", 2.0 + (x - 22.6) * .5)
        c.draw(fr & ~win, "cc", 1)
        c.mark(flank & between(x, 22.35, 25.2) & line(z, 4.87, .13), 2)
        if view in (2, 6):
            c.draw(flank & between(x, 22.4, 23.2) & line(z, 4.56, .1), "grey", 9)
        c.mark((flank | front) & ~line(z, 4.87, .13) & line(z, 4.4, .13), 1)
        c.mark(flank & (np.abs(np.hypot(x - ax, z - 1.75) - 2.25) < .14), 1)
        c.put((np.hypot(x - ax, z - 1.75) < 2.12) & (ay < 3.9), "grey", .6)
        # Front: light brow, one wide pane darker on the left of the screen, rubber seal, air intake.
        c.mark(front & line(z, 8.02, .16), 1)
        win = front & (ay < 3.72) & between(z, 5.0, 7.85)
        shine = y * {3: -1, 4: -1, 5: -1}.get(view, 0)  # to the right of the screen
        band = shine + (z - 6.4) * .7
        c.put(win, "glass", (3.1 if view == 5 else 2.6) + .42 * band + 1.0 * (between(band, .2, 1.5) | between(band, 2.3, 2.9)))
        c.draw(front & (ay < 3.72) & line(z, 7.86, .1), "cc", 1)
        if view in (3, 4, 5):
            c.draw(front & (ay < 3.75) & line(z, 4.9, .1), "grey", 1)
        slot = front & (ay < 2.1) & between(z, 3.25, 4.1)
        c.put(slot, "grey", 1)
        c.draw(slot & line(z, 3.68, .12), "grey", 5)
        c.mark(front & (ay < 2.1) & line(z, 3.12, .12), 1)
        # Back wall: shadow under the roof edge, two windows, two pressed seams.
        c.mark(back & line(z, 7.95, .13), -1)
        fr = back & between(ay, 1.0, 2.95) & between(z, 6.7, 7.75)
        win = back & between(ay, 1.25, 2.7) & between(z, 6.9, 7.6)
        c.put(win, "glass", 3.4)
        c.draw(fr & ~win, "cc", 2)
        c.mark(back & line(ay, .45, .12), -1)
        # Roof: a light rim round a flat panel.
        rim = (line(x, 22.05, .16) | line(x, 25.0, .16)) & (ay < 3.55) | line(ay, 3.5, .13) & between(x, 22, 25)
        c.mark(roof & rim, 1)
        return c.out()

    def bumper(p, n, view):
        x, y, z = p.T
        c = Canvas(p, "grey", 1.6)
        c.draw((n[:, 0] > .4) & (np.abs(y) < 1.1) & between(z, 1.05, 1.5), "grey", 6)
        c.mark(line(z, 2.05, .13), 3)
        return c.out()

    def lamp(p, n, view):
        c = Canvas(p, "grey", 4)
        r = np.hypot(np.abs(p[:, 1]) - 3.1, p[:, 2] - 1.75)
        c.put((n[:, 0] > .3) & (r < .62), "grey", 12.6)
        c.draw((n[:, 0] > .3) & (r < .25), "grey", 14)
        return c.out()

    return [Part(shape, paint),
            Part(union(box(26.6, 27.5, -3.95, 3.95, .85, 2.15, .15), mirror_y(box(25.6, 27.4, 3.3, 4.0, .85, 2.15, .15))), bumper, .3),
            Part(mirror_y(box(27.1, 27.65, 2.4, 3.8, 1.15, 2.35, .12)), lamp, 0, .3)] + ([wheel(23.5, view)] if wheels else [])


def first(kind, view):
    body, wheels, lights = {"coal": (coal_box, (6.5, 10.5), 2.4), "mail": (mail_body, (7.4,), 2.4), "oil": (oil_body, (6.4,), 1.9)}[kind]
    return body() + [wheel(x, view) for x in wheels + (23.6,)] + [chassis(), rear_bumper(), tail_lights(lights)] + cab_first()


def cab_third(view=2, wheels=True):
    """1990s cab: one glass bubble from the roof hoop down to a blue bumper, yellow headlights at its corners."""
    side = prism(1, [(21.4, 1.5), (21.4, 8.2), (22.0, 8.65), (23.5, 8.65), (26.3, 6.3), (27.0, 4.8), (27.3, 3.0), (27.2, 1.1), (25.6, 1.1)], -3.95, 3.95, .4)
    bend = 5.35 if view in (2, 6) else 10  # the windscreen is curved; less so where that would hide the side
    plan = intersect(cyl(2, (27.35 - bend, 0, 6), bend, 8), box(21.4, 30, -3.95, 3.95, 0, 12, .3))
    camber = cyl(0, (24, 0, -8.6), 17.4, 9)
    ax = 23.8 if view in (2, 6) else 23.5
    arch = mirror_y(cyl(1, (ax, 3.6, 1.75), 2.05, 1.1))
    shape = cut(intersect(side, plan, camber), arch)
    if view != 4:
        shape = cut(shape, mirror_y(box(24, 28, 2.95, 5, 0, 1.5)))

    def paint(p, n, view):
        x, y, z = p.T
        ay = np.abs(y)
        flank, back, roof = np.abs(n[:, 1]) > .75, n[:, 0] < -.6, n[:, 2] > .8
        ahead = ~flank & ~back & (x > 23.3)
        c = Canvas(p, "cc", 3.1)
        c.add(~roof & (z < 3), -.5)
        hoop = 22.55 + np.clip(z - 2.8, 0, 9) * .17  # where the glass starts
        if view not in (2, 6):  # a deep blue roof, so that the cab does not look like a flat board
            hoop = np.where(flank, 22.75, np.where(z > 6.6, {4: 24.9}.get(view, 24.9), 22.75))
        door = (view in (3, 5)) & flank & (z < 4.15)
        inside = (x > hoop) & (z > 2.95) & ~door & (z < {0: 0, 1: 7.9, 7: 7.9}.get(view, 20))
        # Side: seam behind the hoop, light edge along the glass, arch lip.
        c.mark(flank & line(z, 2.75, .14) & (x > hoop - .2), 1.5)
        c.mark(flank & line(x, 21.65, .14) & (z < 7.9), 1)
        c.mark(line(x, hoop - .16, .14) & (z > 2.75) & ~back, 1.6)
        c.mark(flank & (np.abs(np.hypot(x - ax, z - 1.75) - 2.25) < .14) & (z < 2.9), 1)
        c.put((np.hypot(x - ax, z - 1.75) < 2.12) & (ay < 3.9), "grey", .6)
        post = 26.1 - np.clip(z - 6, 0, 9) * .95  # corner between the side window and the windscreen
        side_glass = inside & (flank | (ay > 2.9) & (x < post) if view in (2, 6) else flank)
        # Glass: dark side windows, lighter windscreen, a thin post at the corner.
        c.put(side_glass, "glass", 1.0 + (x - 23) * .25 + (.5 if view in (5, 7) else 0))
        shine = y * {3: -1, 4: -1, 5: -1}.get(view, 0)  # to the right of the screen
        band = shine + (z - 5.4) * .7
        c.put(inside & ~side_glass, "glass", (2.8 if view == 5 else 2.2) + .4 * band + 1.1 * (between(band, -.2, 1.2) | between(band, 2.0, 2.6)))
        if view in (2, 3, 5, 6):
            c.draw(inside & (line(x, post, .1) & (ay > 3.2) if view in (2, 6) else (ay > 3.62) & ~flank), "glass", 0)
        if view in (3, 5):  # door under the side window
            c.mark(flank & (x > hoop - .2) & line(z, 4.0, .13), 1.5)
            c.draw(flank & (x > hoop - .2) & line(z, 4.25, .12), "cc", 1)
            c.mark(flank & line(x, 25.3, .1) & (z < 4), -1)
        c.draw((x > hoop) & line(z, 2.95, .12) & ahead, "grey", 1)
        c.draw(inside & line(x, hoop + .1, .1) & ~flank & (view in (3, 4, 5)), "cc", 1)
        if view == 4:  # tyres
            c.put((ay > 3.05) & (z < 1.6), "grey", .8)
        # Bumper: light upper edge, a seam, an air slot between the lamps.
        c.mark(ahead & line(z, 2.65, .14), 1.5)
        c.mark(ahead & line(z, 1.62, .11) & (ay < 1.9), -2)
        c.mark(ahead & line(z, 1.42, .11) & (ay < 1.9), 1)
        # Back wall: shadow under the roof edge, pressed seams.
        c.mark(back & line(z, 7.95, .13), -1)
        c.mark(back & (line(ay, .45, .12) | line(ay, 2.6, .12)) & (z < 7.6), -1)
        c.mark(back & (line(ay, .72, .12) | line(ay, 2.87, .12)) & (z < 7.6), 1)
        rim = line(x, 22.05, .16) & (ay < 3.55) & (view in (2, 6)) | line(ay, 3.5, .13) & between(x, 22, 23.2)
        c.mark(roof & rim, 1)
        return c.out()

    def lamp(p, n, view):
        c = Canvas(p, "yellow", 4.1)
        c.draw(line(np.abs(p[:, 1]), 2.75, .45) & between(p[:, 2], 1.75, 2.25) | (view in (2, 6)) & between(p[:, 2], 1.8, 2.4), "yellow", 5)
        return c.out()

    lamps = [Part(mirror_y(box(26.0, 27.15, 2.2, 3.35, 1.6, 2.4, .15)), lamp, 0, .3)] if view in (2, 3, 4, 5, 6) else []
    return [Part(shape, paint)] + lamps + ([wheel(23.5, view)] if wheels else [])
