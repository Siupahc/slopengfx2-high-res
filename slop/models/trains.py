"""Trial: British Rail diesels for spritekit. Measured on the 1x sheet.

x 0 and 27 are the ends, y to the right, z up from the rail. Locomotives are the same at both ends.
"""
import numpy as np
from spritekit import Part, box, cyl, intersect, mirror_y, prism, solid, union
from road_lorries import Canvas, between, line

L, W, FLOOR = 27.0, 4.0, 2.4
ROOF_DETAILS = True  # off: the bare roof, to find where upstream's own roof pixels can go
CAMBER = cyl(0, (13.5, 0, 2.5), 6.9, 20)  # roof


def hull():
    return intersect(box(0, L, -W, W, FLOOR, 12, .35), CAMBER)


def nosed_hull():
    """Cabs set back behind a bonnet at both ends."""
    side = [(0, FLOOR), (0, 6.6), (.5, 7.1), (2.6, 7.3), (3.6, 9.6), (23.4, 9.6), (24.4, 7.3), (26.5, 7.1), (27, 6.6), (27, FLOOR)]
    return intersect(prism(1, side, -W, W, .3), CAMBER)


def ends(p, n):
    """Distance from the nearer end, its outward normal, and which end it is."""
    front = p[:, 0] > L / 2
    return np.where(front, L - p[:, 0], p[:, 0]), np.where(front, n[:, 0], -n[:, 0]), front


def screen_right(y, front, view):
    """y as seen on that end, growing to the right of the screen."""
    return np.where(front, -y, y)


def roof(c, x, y, z, up, view):
    s = y if view in (0, 1, 2, 7) else -y
    c.put(up, "grey", np.interp(s, [-4, -2.5, 0, 2, 2.8, 3.4, 4], [.2, .6, 1.4, 2.6, 3.4, 2.4, 1.2]))


def windscreen(c, win, frame, s, z, z0):
    c.put(win, "glass", 2.2 + .35 * s + .8 * between(s + .7 * (z - z0), .3, 1.6))
    c.draw(frame & ~win, "grey", 0)


def cab_end(c, x, y, z, n, d, out, front, view):
    """Yellow end: two windscreens, headcode box, white lamps, a seam under the windows."""
    ay, s = np.abs(y), screen_right(y, front, view)
    face = out > .45
    c.put(face, "yellow", 4.6 + .28 * s)
    fr = face & (ay < 3.5) & between(z, 5.75, 8.0)
    win = face & between(ay, .3, 3.25) & between(z, 6.0, 7.75)
    windscreen(c, win, fr, s, z, 6.9)
    c.mark(face & line(z, 5.45, .13), 1)
    c.mark(face & line(z, 5.15, .13), -1)
    code = face & (ay < 1.5) & between(z, 4.0, 4.9)
    c.draw(code, "grey", 1)
    c.draw(code & line(z, 4.45, .15) & (ay < 1.2) & ~line(ay, .4, .12), "grey", 12)
    lamp = np.hypot(ay - 2.9, z - 3.5)
    c.draw(face & (lamp < .62), "yellow", 2)
    c.draw(face & (lamp < .42), "grey", 14)
    c.mark(face & (ay < 2.2) & line(z, 3.2, .12), -1)


def buffers():
    def paint(p, n, view):
        c = Canvas(p, "grey", 5)
        c.put(np.abs(n[:, 0]) > .6, "grey", 7)
        return c.out()
    pads = mirror_y(union(cyl(0, (L + .5, 2.75, 2.55), .55, .22), cyl(0, (-.5, 2.75, 2.55), .55, .22),
                          cyl(0, (L + .2, 2.75, 2.55), .28, .3), cyl(0, (-.2, 2.75, 2.55), .28, .3)))
    return [Part(pads, paint, 0, .2), Part(union(box(L - .1, L + .15, -3.7, 3.7, 1.7, 2.5), box(-.15, .1, -3.7, 3.7, 1.7, 2.5)), solid("grey", 2), 0, .2)]


def louvres(c, side, x, z, x0, x1, z0, z1):
    where = side & between(x, x0, x1) & between(z, z0, z1)
    c.draw(where, "grey", 1)
    c.draw(where & (np.floor((z - z0) / .25) % 2 == 1) & between(x, x0 + .25, x1 - .25), "grey", 4)


def diesel_25(view):
    """SH/Hendry 25: flat ends, orange cantrail, blue sides."""
    def paint(p, n, view):
        x, y, z = p.T
        d, out, front = ends(p, n)
        side, up = np.abs(n[:, 1]) > .6, n[:, 2] > .55
        c = Canvas(p, "cc", 2.6)
        roof(c, x, y, z, up, view)
        # Roof: exhaust fans, panel seams.
        for at in (4.6, 22.4) * ROOF_DETAILS:
            r = np.hypot(x - at, y * .9)
            c.draw(up & (r < 1.25), "grey", 0)
            c.draw(up & (np.abs(r - 1.25) < .14), "grey", 4)
            c.draw(up & (r < 1.0) & (line(x, at, .12) | line(y, 0, .12)), "grey", 3)
        for at in (8.5, 13.5, 18.5) * ROOF_DETAILS:
            c.mark(up & line(x, at, .12), -1)
        c.mark(up & ROOF_DETAILS & (np.abs(y) < 1.6) & (line(x, 10, .12) | line(x, 17, .12)), 1)
        rail = side & between(z, 7.45, 8.3) & (d > .7)
        c.put(rail, "yellow", 3.6)
        c.draw(side & line(z, 7.42, .12) & (d > .7), "cc", 0)
        c.put(up & (d < .75), "yellow", 4.4)
        # Cab door and window, engine-room louvres and windows, a light stripe low down.
        fr = side & between(d, .7, 3.4) & between(z, 5.4, 7.3)
        win = side & between(d, .95, 3.15) & between(z, 5.65, 7.05)
        c.put(win, "glass", 2.6)
        c.draw(fr & ~win, "grey", 0)
        c.draw(fr & line(z, 5.52, .12), "glass", 5)
        c.mark(side & (line(d, 3.9, .12) | line(d, 5.6, .12)) & between(z, 2.8, 7.3), -1)
        c.draw(side & (line(d, 3.65, .1) | line(d, 5.85, .1)) & between(z, 3.0, 5.2), "grey", 9)
        w2 = side & between(d, 4.25, 5.3) & between(z, 5.7, 7.0)
        c.draw(w2, "glass", 1)
        louvres(c, side, d, z, 7.0, 9.1, 3.8, 6.9)
        for k in range(3):
            c.draw(side & between(x, 10.6 + 2.1 * k, 12.2 + 2.1 * k) & between(z, 5.9, 6.8), "grey", 1)
            c.draw(side & between(x, 10.6 + 2.1 * k, 12.2 + 2.1 * k) & line(z, 5.78, .12), "cc", 6)
        plate = side & between(x, 11.6, 15.4) & between(z, 4.1, 5.0)
        c.draw(plate & (line(z, 4.2, .12) | line(z, 4.9, .12) | (np.floor(x * 4) % 3 == 0)), "cc", 6)
        c.mark(side & line(z, 3.15, .13), 1)
        c.mark(side & line(z, 2.75, .13), -1)
        cab_end(c, x, y, z, n, d, out, front, view)
        return c.out()
    return [Part(hull(), paint)] + buffers()


def diesel_37(view):
    """UU/37: bonnets in front of the cabs."""
    def paint(p, n, view):
        x, y, z = p.T
        ay = np.abs(y)
        d, out, front = ends(p, n)
        side, up, s = np.abs(n[:, 1]) > .6, n[:, 2] > .55, screen_right(y, front, view)
        c = Canvas(p, "cc", 2.6)
        roof(c, x, y, z, up & (d > 3.3), view)
        for at in (7.0, 20.0) * ROOF_DETAILS:
            r = np.hypot(x - at, y * .9)
            c.draw(up & (r < 1.25), "grey", 0)
            c.draw(up & (np.abs(r - 1.25) < .14), "grey", 4)
            c.draw(up & (r < 1.0) & (line(x, at, .12) | line(y, 0, .12)), "grey", 3)
        for at in (10.0, 13.5, 17.0) * ROOF_DETAILS:
            c.mark(up & line(x, at, .12), -1)
        rail = side & between(z, 7.45, 8.3) & (d > 6.2)
        c.put(rail, "yellow", 3.6)
        c.draw(side & line(z, 7.42, .12) & (d > 6.2), "cc", 0)
        # Cab: windscreen above the bonnet, side window, door.
        screen = (out > .4) & (z > 7.2) & (d > 1.5)
        win = screen & between(ay, .25, 3.2) & between(z, 7.55, 8.7)
        c.put(screen, "cc", 3.4)
        windscreen(c, win, screen & (ay < 3.45) & between(z, 7.3, 8.95), s, z, 8.1)
        fr = side & between(d, 3.5, 5.7) & between(z, 5.9, 8.0)
        win = side & between(d, 3.75, 5.45) & between(z, 6.15, 7.75)
        c.put(win, "glass", 2.6)
        c.draw(fr & ~win, "grey", 0)
        c.draw(fr & line(z, 6.02, .12), "glass", 5)
        c.mark(side & (line(d, 6.0, .12) | line(d, 3.2, .12)) & between(z, 2.8, 7.2), -1)
        c.draw(side & line(d, 6.3, .1) & between(z, 3.0, 5.2), "grey", 9)
        louvres(c, side, d, z, 7.0, 9.1, 3.8, 6.9)
        c.mark(side & line(z, 5.0, .12) & between(x, 10, 17), -1)
        c.mark(side & (line(x, 10.2, .12) | line(x, 13.5, .12) | line(x, 16.8, .12)) & between(z, 2.8, 7.2), -1)
        c.mark(side & line(z, 3.15, .13), 1)
        c.mark(side & line(z, 2.75, .13), -1)
        # Nose: yellow with doors, headcode discs and lamps; blue on top.
        face = (out > .45) & (d < 1.4)
        c.put(face, "yellow", 4.6 + .28 * s)
        c.mark(face & line(ay, .08, .14) & between(z, 3.2, 6.2), -2)
        c.mark(face & (ay < 1.7) & (line(z, 6.2, .12) | line(z, 3.2, .12)), -1)
        c.mark(face & line(ay, 1.7, .12) & between(z, 3.2, 6.2), -1)
        for u, v in ((0, 6.55), (2.9, 3.5)):
            r = np.hypot(ay - u, z - v)
            c.draw(face & (r < .62), "yellow", 2)
            c.draw(face & (r < .42), "grey", 14)
        c.mark((n[:, 2] > .6) & (d < 3) & line(ay, .1, .13), -1)
        return c.out()
    return [Part(nosed_hull(), paint)] + buffers()


def railcar(view):
    """Manley-Morel VT: grey window band over blue, yellow driving end, gangway at the back."""
    bays = [(1.1, 2.9), (4.1, 5.9), (8.1, 10.9), (12.1, 14.9), (16.1, 18.9), (21.1, 22.9), (24.1, 25.8)]

    def paint(p, n, view):
        x, y, z = p.T
        ay = np.abs(y)
        d, out, front = ends(p, n)
        side, up = np.abs(n[:, 1]) > .6, n[:, 2] > .55
        c = Canvas(p, "cc", 2.6)
        roof(c, x, y, z, up, view)
        for at in (5.5, 13.5, 21.5) * ROOF_DETAILS:
            c.draw(up & (np.hypot(x - at, y) < .55), "grey", 5)
            c.draw(up & (np.hypot(x - at, y) < .3), "grey", 0)
        for at in (9.5, 17.5) * ROOF_DETAILS:
            c.mark(up & line(x, at, .12), -1)
        c.draw(side & line(z, 8.3, .13), "cc", 2)
        c.put(side & (x > .9) & between(z, 4.5, 8.15), "grey", 10)
        for a, b in bays:
            fr = side & between(x, a - .25, b + .25) & between(z, 5.2, 7.5)
            win = side & between(x, a, b) & between(z, 5.45, 7.25)
            c.put(win, "glass", 1.0 + (x - a) * .55)
            c.draw(fr & ~win, "grey", 3)
            c.draw(side & between(x, a - .25, b + .25) & line(z, 5.32, .12), "grey", 13)
            c.draw(win & line(z, 6.85, .1), "glass", 0)
        for at in (7.1, 20.1):  # doors
            door = side & between(x, at - .9, at + .75) & between(z, 2.7, 7.9)
            c.put(door & (z > 4.5), "grey", 7)
            c.draw(door & (line(x, at - .85, .12) | line(x, at + .7, .12) | line(x, at - .05, .1)), "grey", 3)
            c.draw(door & between(np.abs(x - at + .05), .2, .6) & between(z, 5.4, 7.1), "glass", 1)
        c.draw(side & line(z, 4.5, .12), "cc", 0)
        c.mark(side & line(z, 3.1, .13), 1)
        c.mark(side & line(z, 2.7, .13), -1)
        c.put((side | up) & (d < .8) & front, "yellow", 4.4)
        cab_end(c, x, y, z, n, d, np.where(front, out, 0), front, view)
        # Back wall: gangway bellows round a door with a window.
        back = n[:, 0] < -.6
        c.put(back & (ay < 2.3), "grey", 1)
        c.draw(back & (line(ay, 2.2, .14) | (ay < 2.3) & line(z, 8.0, .14)), "grey", 0)
        c.draw(back & between(ay, 1.5, 1.75) & (z < 7.6), "grey", 3)
        c.put(back & (ay < 1.45) & (z < 7.5), "grey", 2.4)
        win = back & (ay < 1.0) & between(z, 5.4, 7.0)
        c.put(win, "glass", 2.6 + .5 * y)
        return c.out()
    return [Part(hull(), paint)] + buffers()


MODELS = {3: diesel_25, 4: diesel_37, 7: railcar}
