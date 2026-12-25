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

    def put(self, where, ramp, value):
        self.ramp = np.where(where, R[ramp], self.ramp)
        self.value = np.where(where, value, self.value)

    def add(self, where, delta):
        self.value = self.value + np.where(where, delta, 0)

    def out(self):
        return self.ramp, self.value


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
    side = prism(1, [(21.4, 1.7), (21.4, 8.2), (22.0, 8.6), (25.1, 8.6), (25.8, 8.1), (27.0, 4.9), (27.1, 1.7)], -3.95, 3.95, .4)
    plan = prism(2, [(21.4, -3.95), (26.4, -3.95), (27.15, -3.0), (27.15, 3.0), (26.4, 3.95), (21.4, 3.95)], 1, 12, .2)
    arch = mirror_y(cyl(1, (23.5, 3.6, 1.75), 2.12, 1.1))
    shape = cut(intersect(side, plan), arch)
    visor = prism(1, [(25.1, 8.2), (25.1, 8.75), (26.2, 8.15), (26.1, 7.85)], -3.4, 3.4, .12)

    def paint(p, n, view):
        x, y, z = p.T
        c = Canvas(p, "cc", 2.9)
        flank = np.abs(n[:, 1]) > .6
        low = z < 3.55
        c.add(low, -1.0)
        c.add(line(z, 3.62, .13), 1.4)
        # Door: seam, window with frame, handle.
        door = flank & between(x, 21.9, 25.4) & between(z, 2.3, 8.0)
        c.add(door & (line(x, 21.95, .12) | line(x, 25.3, .12) | line(z, 7.95, .1)), -1.1)
        right = 25.05 - np.clip(z - 6.4, 0, 9) * .28
        fr = flank & between(x, 22.2, right + .28) & between(z, 4.85, 7.75)
        win = flank & between(x, 22.5, right) & between(z, 5.15, 7.5)
        glass(c, win, x, z, fr & ~win, 2.2, .8)
        c.add(flank & between(x, 22.3, 23.2) & line(z, 4.55, .16), 2.2)
        # Windscreen: wraps round the corners, dark rubber seal, reflection brighter to the right.
        front = (n[:, 0] > .3) & (x > 24.9)
        fr = front & (np.abs(y) < 3.85) & between(z, 4.7, 8.0)
        win = front & (np.abs(y) < 3.7) & between(z, 5.0, 7.8)
        glass(c, win, y, z, fr & ~win, 2.9, .7)
        for y0 in (-2.4, .6):  # wipers
            c.put(win & line(y - y0, (z - 5.0) * 1.5, .17) & (z < 6.2), "grey", .8)
        c.put(front & line(z, 4.8, .13) & (np.abs(y) < 3.5), "grey", 1)
        # Air intake below the badge.
        slot = front & (np.abs(y) < 2.15) & between(z, 3.35, 4.45)
        c.put(slot, "grey", 1.2 + 2.0 * (np.cos(z * 2 * np.pi / .5) > .2))
        # Rain gutter over the doors, inside of the wheel arch.
        c.add(flank & line(z, 7.98, .14), 1.7)
        c.add(flank & line(z, 7.7, .12), -.8)
        c.put((np.hypot(x - 23.5, z - 1.75) < 2.2) & ~(np.abs(y) > 3.9), "grey", .6)
        # Two small windows in the back wall.
        back = n[:, 0] < -.6
        fr = back & between(np.abs(y), 1.0, 3.0) & between(z, 6.7, 8.15)
        win = back & between(np.abs(y), 1.3, 2.7) & between(z, 6.95, 7.95)
        glass(c, win, y, z, fr & ~win, 3.6, .7)
        # Seams across the roof.
        c.add((n[:, 2] > .8) & (line(x, 22.1, .13) | line(x, 24.9, .13)), 1.2)
        return c.out()

    def bumper(p, n, view):
        x, y, z = p.T
        c = Canvas(p, "grey", 1.4)
        c.add(z > 1.75, 1.2)
        c.put((n[:, 0] > .5) & (np.abs(y) < 1.1) & between(z, .95, 1.55), "grey", 7.5)
        return c.out()

    def lamp(p, n, view):
        c = Canvas(p, "grey", 5)
        r = np.hypot(np.abs(p[:, 1]) - 3.1, p[:, 2] - 1.75)
        c.put((n[:, 0] > .3) & (r < .62), "grey", 13)
        return c.out()

    def mirror(p, n, view):
        return Canvas(p, "grey", 2.2).out()
    return [Part(shape, paint), Part(visor, solid("cc", 3.6)),
            Part(union(box(26.6, 27.5, -3.95, 3.95, .85, 2.15, .15), mirror_y(box(25.6, 27.4, 3.3, 4.0, .85, 2.15, .15))), bumper, .4),
            Part(mirror_y(box(27.1, 27.65, 2.4, 3.8, 1.15, 2.35, .12)), lamp, .2),
            Part(mirror_y(box(25.75, 26.1, 4.0, 4.3, 5.7, 7.2, .1)), mirror, .2)] + ([wheel(23.5, view)] if wheels else [])


def first(kind, view):
    body, wheels, lights = {"coal": (coal_box, (6.5, 10.5), 2.4), "mail": (mail_body, (7.4,), 2.4), "oil": (oil_body, (6.4,), 1.9)}[kind]
    return body() + [wheel(x, view) for x in wheels + (23.6,)] + [chassis(), rear_bumper(), tail_lights(lights)] + cab_first()


def second_body(kind, view):
    """Body without the rounded mudguards of the first generation."""
    return {"coal": lambda: coal_box(False)}[kind]() + [wheel(x, view) for x in (6.5, 10.5)] + [chassis(), rear_bumper(), tail_lights()]
