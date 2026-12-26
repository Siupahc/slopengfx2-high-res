"""The four ships for pixelkit. x forward, y to the right, z up from the bottom of the hull; units are 1x pixels.

Decks are flat olive plates with seams. The mottled noise of the 1x decks is not repeated at 4x: only a few flat stains.
"""
import numpy as np
from pixelkit import Pen, between, dimetric
from spritekit import box, cut, cyl, ellipsoid, intersect, mirror_y, prism, union, value_noise

SIZE = (96, 96)
CENTRE = (0, 0, 5)


def outline(half, beam, bow, stern=3.0, blunt=.0, steps=10):
    """Plan of a hull: straight sides, a rounded bow that is bow long, cut corners at the stern."""
    a = np.linspace(0, 1, steps)
    side = [(half - bow + bow * t, beam * (1 - t ** 2.2) ** .8 * (1 - blunt) + beam * blunt * (t < 1)) for t in a]
    pts = [(-half, beam - stern), (-half + stern * .45, beam - stern * .35), (-half + stern, beam)] + side
    return pts + [(x, -y) for x, y in reversed(pts[:-1])]


def grow(f, d):
    return lambda p: f(p) - d


def hull(plan, low, rim, deck, wall=.75, sheer=None):
    """Bottom half and upper half of the hull, and the deck between bulwarks. sheer: (x0, rise) lifts the bow."""
    tall = prism(2, plan, low, 40)
    inner = grow(prism(2, plan, low, deck + .12 + wall), -wall)
    if sheer:
        x0, up = sheer
        top = prism(1, [(-99, low - .1), (-99, rim), (x0, rim), (x0 + 6, rim + up), (99, rim + up), (99, low - .1)], -99, 99)
    else:
        top = box(-99, 99, -99, 99, low - .1, rim)
    inner2 = grow(prism(2, plan, -5, 60), -wall)
    upper = cut(intersect(tall, top), intersect(inner2, box(-99, 99, -99, 99, deck, 99)))
    bottom = grow(prism(2, [(x * .955, y * .95) for x, y in plan], .4, low + .5), 0)
    return upper, bottom, inner


def paint_hull(p, who, rim, sheer=0, line_=True):
    """Blue topsides with a light rail on top, black below the water line."""
    top = p.who == who
    p.shade(top, "cc", 2.6, 1.9, 1.5, .4)
    flat = top & (p.nz > .7)
    side = top & ~flat
    p.put(flat, "cc", np.where(p.border(flat, "t"), 6, 5))
    inner = side & (p.kind >= 0) & _inside(p)
    p.put(inner, "grey", np.where(p.z > rim - .5, 1, 0))
    outer = side & ~inner
    low = p.level(p.z, 3.6, outer)
    p.add(low, -1)
    p.add(p.border(outer, "b") & outer, -1)
    black = p.who == who + 1
    p.put(black, "grey", np.where(p.z > 1.9, 1, 0))
    p.put(p.level(p.z, 1.9, black), "grey", 2)


def _inside(p):
    """Faces of the bulwark that look inwards: towards the middle of the ship."""
    return (p.ny * p.y + p.nx * np.sign(p.x) * np.where(np.abs(p.x) > 20, 3, 0) < 0)


def paint_deck(p, who, seams=(), panels=(), stain=3):
    deck = p.who == who
    p.put(deck, "olive", 1)
    blot = np.stack([p.x, p.y, p.x * 0], -1).reshape(-1, 3)
    n = value_noise(np.where(np.abs(blot) > 90, 0, blot), (2.6, 1.7, 1), stain).reshape(deck.shape)
    p.put(deck & (n > .38), "olive", 2)
    p.put(deck & (n < -.52), "olive", 0)
    for x0, x1, y0, y1 in panels:  # raised plates
        plate = deck & between(p.x, x0, x1) & between(p.y, y0, y1)
        p.put(plate, "olive", 2)
        p.put(plate & (n > .45), "olive", 3)
        p.put(p.border(plate, "t"), "olive", 3)
        p.put(p.border(plate, "b"), "olive", 0)
    for at in seams:
        p.put(deck & between(p.x, at - .35, at + .35), "grey", 0)
        p.put(p.seam(at + .35, deck) if p.view not in (0, 1, 7) else p.seam(at - .35, deck), "olive", 3)


def white(p, where, base=10.5):
    p.shade(where, "grey", base, 3.0, 2.2, 1.6)


def row_of_windows(p, face, coord, z0, z1, start, pitch, width, stop=99):
    k = (coord - start) % pitch
    win = face & between(p.z, z0, z1) & (k < width) & between(coord, start, stop)
    p.put(win, "glass", np.where(p.border(win, "b"), 2, 0))


def ring_hatch(x, y, r=2.7, h=.9, deck=4.5):
    return union(cut(cyl(2, (x, y, deck + h / 2), r, h / 2), cyl(2, (x, y, deck + h), r - .95, h / 2 + .1)), cyl(2, (x, y, deck), r - .5, .15))


def paint_rings(p, who, deck=4.5):
    here = p.who == who
    p.shade(here, "grey", 5.4, 2.0, 3.2, 1.0)
    p.put(here & (p.z < deck + .4) & (p.nz > .6), "grey", 0)


def paint_box(p, who, base=3.2):
    here = p.who == who
    p.shade(here, "cc", base, 1.6, 2.8, .2)
    top = here & (p.nz > .7)
    p.put(p.border(top, "tl"), "cc", 6)
    p.add(p.border(here, "b"), -1)


def mast(p, x, y, z0, z1, cross=0, tone=12):
    p.wire([(x, y, z0), (x, y, z1)], "grey", tone)
    p.wire([(x, y, z0), (x, y, z1)], "grey", tone - 4, shift=1)
    if cross:
        p.wire([(x, y - cross, z1 - 1.6), (x, y + cross, z1 - 1.6)], "grey", tone - 1)
    p.wire([(x, y, z0), (x, y, z0 + .3)], "grey", 5)


def funnel(p, who, top):
    here = p.who == who
    p.shade(here, "cc", 2.2, 2.0, 1.5, .4)
    p.put(here & (p.z > top - 1.5), "grey", 1)
    p.put(here & (p.nz > .7), "grey", 0)
    p.put(p.border(here & (p.nz > .7), "t"), "grey", 3)


def boats(p, who):
    here = p.who == who
    p.shade(here, "boat", 3.4, 1.8, 2.0, 0)
    p.put(p.border(here, "b"), "boat", 0)
    up = here & (p.nz > .6)
    p.put(p.border(up, "t"), "boat", 6)


def oil_tanker(view):
    plan = outline(36.3, 9.4, 15, 4)
    top, bottom, deck = hull(plan, 3.0, 5.8, 4.5)
    house = union(box(-29, -22, -7.6, 7.6, 4, 9.8, .1), box(-28.2, -22.4, -3.4, 3.4, 9, 12.2, .1), box(-27, -23.4, -7.9, 7.9, 9, 10.4, .1))
    stack = cyl(2, (-27.2, 0, 12), 1.35, 3.2, .1)
    boxes = union(box(-19.6, -13.8, 2.6, 7.4, 4, 7.0, .15), box(18, 23.6, 1.6, 6.2, 4, 7.0, .15))
    rings = union(*[ring_hatch(x, y) for x, y in ((-16.6, -4.6), (6.4, -5.6), (6.4, 0), (6.4, 5.6), (20.6, -3.8))])
    boat = mirror_y(union(box(-28.6, -26.4, 6.2, 7.7, 9.9, 11.2, .5), box(-25.4, -23.0, 6.6, 7.9, 10.4, 11.5, .5)))
    m = dimetric(view, SIZE, CENTRE)
    p = Pen([top, bottom, deck, house, stack, boxes, rings, boat], view, matrix=m, size=SIZE)
    who = p.who
    paint_hull(p, 0, 5.8)
    paint_deck(p, 2, (-12, -1, 1.4, 11.8), ((-10.6, -2.2, -7.6, 7.6),), 3)
    white(p, who == 3)
    face = (who == 3) & (p.nx > .7)
    for z in (5.6, 7.7):
        row_of_windows(p, face, p.y, z, z + .95, -6.9, 1.9, .95, 7)
    row_of_windows(p, face, p.y, 10.5, 11.5, -2.9, 1.15, .8, 3)
    rear = (who == 3) & (p.nx < -.7)
    p.add(rear, -1)
    row_of_windows(p, rear, p.y, 7.4, 8.4, -6.6, 2.65, .95, 7)
    p.put(rear & between(p.z, 4, 6.6) & (np.abs(np.abs(p.y) - 3.4) < .6), "grey", 3)
    side = (who == 3) & (np.abs(p.ny) > .7) & (p.z < 9.5)
    row_of_windows(p, side, p.x, 7.4, 8.4, -28.2, 1.7, .9, -22.6)
    row_of_windows(p, side, p.x, 5.3, 6.3, -28.2, 1.7, .9, -22.6)
    p.add(p.level(p.z, 9.3, (who == 3) & (p.nz < .5)), -3)
    funnel(p, 4, 15.2)
    paint_box(p, 5)
    paint_rings(p, 6)
    boats(p, 7)
    mast(p, 16.4, 0, 4.6, 12.4, 0)
    mast(p, -33.4, 0, 4.6, 11.8, 0, 10)
    p.wire([(-24, -2.6, 12.2), (-24, -2.6, 14.6)], "grey", 1)
    p.wire([(-24, 2.6, 12.2), (-24, 2.6, 14.6)], "grey", 1)
    return p


def crane(p, x):
    """Deck crane: post with a jib towards the stern."""
    for shift, d in ((0, 0), (1, 0), (2, -1)):
        p.wire([(x, 0, 4.6), (x, 0, 8.4)], "boat", 6 + 2 * d, shift=shift)
        p.wire([(x, 0, 8.4), (x, 0, 13.4)], "crane", 4 + 2 * d, shift=shift)
    p.wire([(x, 0, 12.4), (x - 6.4, 0, 11.8)], "crane", 4, 3)
    p.wire([(x, 0, 12.0), (x - 6.4, 0, 11.4)], "crane", 2)
    p.wire([(x, 0, 13.6), (x - 5.4, 0, 12.4)], "crane", 5, 2)
    for k in (.3, .62):
        p.wire([(x - 6.4 * k, 0, 13.6 - 1.3 * k), (x - 6.4 * k, 0, 12.4)], "crane", 3, 2)
    p.wire([(x - 6.4, 0, 11.9), (x - 7.4, 0, 11.8)], "boat", 6, 2)
    p.wire([(x - 6.4, 0, 11.4), (x - 6.4, 0, 9.4)], "grey", 5)
    p.wire([(x + .6, 0, 12.6), (x + 1.4, 0, 12.6)], "boat", 6, 2)


def cargo_ship(view):
    plan = outline(43, 9.4, 14, 4)
    top, bottom, deck = hull(plan, 3.0, 5.8, 4.5, sheer=(22, 1.6))
    house = union(box(-31, -19.4, -8.5, 8.5, 4, 10.4, .1), box(-30, -20.2, -6.0, 6.0, 9, 13.0, .1), box(-24.6, -20.6, -8.8, 8.8, 9.6, 11.4, .1), box(-27.6, -21.4, -4, 4, 12, 14.4, .4))
    stack = union(prism(1, [(-33.6, 9), (-29.6, 9), (-29.2, 15.2), (-32.2, 15.2)], -1.5, 1.5, .3))
    aft = union(box(-40.4, -31, -4.8, 4.8, 4, 7.6, .15), box(-37.6, -31, -3, 3, 7, 9.4, .15))
    holds = union(*[box(a, b, -7.6, 7.6, 4, 5.1, .05) for a, b in ((-15.6, .4), (5.0, 21.4))])
    boat = mirror_y(box(-37.8, -33.2, 4.9, 6.6, 7.9, 9.3, .6))
    winch = mirror_y(union(cyl(0, (-34.6, 7.3, 5.6), .9, 1.6), box(-36.8, -32.6, 6.9, 7.7, 4, 5.4)))
    post = mirror_y(union(*[cyl(2, (x, 6.8, 5.6), .35, 1.0) for x in (-17.4, 2.7, 23.2, 31)]))
    m = dimetric(view, SIZE, CENTRE)
    p = Pen([top, bottom, deck, house, stack, aft, holds, boat, winch, post], view, matrix=m, size=SIZE)
    who = p.who
    paint_hull(p, 0, 5.8)
    paint_deck(p, 2, (25,), (), 8)
    white(p, who == 3)
    face = (who == 3) & (p.nx > .7)
    for z in (5.8, 8.0):
        row_of_windows(p, face, p.y, z, z + 1, -7.7, 2.15, .95, 7.7)
    row_of_windows(p, face, p.y, 11.5, 12.5, -5.2, 1.6, 1.0, 5.4)
    side = (who == 3) & (np.abs(p.ny) > .7)
    for z in (5.0, 6.7, 8.4):
        row_of_windows(p, side, p.x, z, z + 1, -28 if z < 8 else -26.4, 2.0, .95, -21.4)
    row_of_windows(p, side, p.x, 11.4, 12.4, -29, 1.8, .95, -25)
    p.add(p.level(p.z, 10.0, (who == 3) & (p.nz < .5)), -3)
    p.add(p.level(p.z, 7.45, side), -1)
    p.shade(who == 4, "cc", 2.2, 2.0, 1.5, .4)
    p.put((who == 4) & (p.z > 13.7), "grey", 8)
    p.put((who == 4) & (p.nz > .7), "grey", 9)
    p.put((who == 4) & (p.nz > .7) & ~p.border((who == 4) & (p.nz > .7)), "grey", 0)
    p.shade(who == 5, "grey", 5.5, 2.4, 2.4, .8)
    row_of_windows(p, (who == 5) & (np.abs(p.ny) > .7), p.x, 5.6, 6.6, -39.4, 2.2, 1, -32)
    hold = who == 6
    p.put(hold, "grey", 4)
    p.put(hold & (p.nz < .5), "grey", 3)
    for a, b in ((-15.6, .4), (5.0, 21.4)):
        open_ = hold & (p.nz > .6) & between(p.x, a + .6, b - .6) & (np.abs(p.y) < 7.0)
        p.put(open_, "grey", 0)
        i, j = p.count(open_)
        p.put(open_ & p.border(open_, "l") if view != 4 else p.border(open_, "t"), "grey", 1)
        for at in np.linspace(a, b, 5)[1:-1]:  # covers folded away leave their rails
            p.put(p.seam(at, open_), "grey", 1)
    boats(p, 7)
    p.shade(who == 8, "crane", 2.2, 1.0, 1.6, 0)
    p.shade(who == 9, "grey", 6, 2, 3, 0)
    crane(p, 2.6)
    crane(p, 23.4)
    mast(p, 33.6, 0, 5, 13.4, 1.4)
    mast(p, -25, 0, 14.4, 17.2, 1.2)
    mast(p, -36.4, 0, 9.4, 12.4, 0, 9)
    return p


def ferry(view):
    plan = outline(26, 7.9, 9.5, 1.2)
    top, bottom, deck = hull(plan, 3.6, 5.6, 4.6)
    ramp = box(-28, -20.6, -4.0, 4.0, 3.0, 9)
    top, deck = cut(top, box(-28, -25, -3.6, 3.6, 3.7, 9)), cut(deck, ramp)
    band = cut(box(-17, 13, -6.2, 6.2, 4.2, 6.4, .1), box(-20, -11.6, -3.6, 3.6, 3, 9.8))
    aft = cut(box(-15.4, -10, -5.9, 5.9, 5, 11.6, .1), box(-20, -11.6, -3.6, 3.6, 3, 9.8))
    legs = mirror_y(box(-17.2, -15.0, 4.3, 5.9, 4, 9.4, .1))
    mid = box(-10.4, 7, -5.0, 5.0, 5, 8.0, .1)
    front = prism(1, [(5.4, 4.2), (7.2, 13.4), (12.4, 13.4), (13.2, 9.0), (13.2, 4.2)], -6.1, 6.1, .1)
    stack = union(box(-5.0, 2.6, -1.8, 1.8, 7, 10.6, .5), cyl(0, (0, 0, 11.4), .1, .1))
    ring = cut(cyl(2, (.4, 0, 11.6), 2.1, 1.2, .1), cyl(2, (.4, 0, 13), 1.2, 1.4))
    boat = mirror_y(union(box(-8.6, -3.2, 5.1, 6.5, 7.2, 8.9, .5), box(-1.8, 2.0, 5.1, 6.5, 7.2, 8.9, .5)))
    m = dimetric(view, SIZE, CENTRE)
    p = Pen([top, bottom, deck, band, aft, legs, mid, front, stack, ring, boat], view, matrix=m, size=SIZE)
    who = p.who
    paint_hull(p, 0, 5.6)
    paint_deck(p, 2, (), (), 5)
    p.put((who == 0) & (p.nz > .7) & (p.z < 5.2) & (p.x < -19), "grey", 1)  # where cars drive on
    p.put(p.border((who == 0) & (p.nz > .7) & (p.z < 5.2) & (p.x < -19), "t"), "grey", 0)
    p.put((who == 2) & between(p.x, -20.6, -11) & (np.abs(p.y) < 3.6), "grey", 1)
    p.put((who == 1) & (p.nz > .6), "grey", 1)
    for k in (3, 4, 5, 7):
        white(p, who == k)
    p.add((who == 4) & (p.nz > .7), -2)
    p.put(((who == 4) | (who == 3)) & (p.nx < -.6) & (np.abs(p.y) < 3.6), "grey", 0)
    p.put(((who == 4) | (who == 3)) & (p.x < -11) & (np.abs(p.y) < 3.7) & (np.abs(p.ny) > .6), "grey", 1)
    p.shade(who == 6, "grey", 5.6, 2.2, 2.0, .8)
    deckline = (who == 6) & (p.nz > .7)
    for at in (-7, -3.4, .2, 3.8):
        p.add(p.seam(at, deckline), -1)
    side = np.abs(p.ny) > .7
    row_of_windows(p, (who == 3) & side, p.x, 4.8, 5.8, -16.4, 1.9, .95, 12.6)
    row_of_windows(p, (who == 7) & side, p.x, 7.0, 8.0, 7.6, 1.9, .95, 12.6)
    row_of_windows(p, (who == 7) & side, p.x, 9.4, 10.4, 7.9, 1.9, .95, 12.4)
    row_of_windows(p, (who == 4) & side & (np.abs(p.y) > 5), p.x, 7.0, 8.0, -14.8, 1.9, .95, -10.4)
    face = (who == 7) & (p.nx > .5)
    for z in (5.6, 7.6, 9.8, 11.7):
        row_of_windows(p, face, p.y, z, z + 1, -5.6, 1.62, .9 if z < 11 else 1.3, 5.6)
    p.add(p.level(p.z, 13.0, (who == 7) & (p.nz < .5)), -3)
    p.shade(who == 8, "cc", 2.2, 1.8, 1.6, .4)
    p.shade(who == 9, "grey", 6.4, 2.6, 2.6, 1)
    p.put((who == 9) & (np.hypot(p.x - .4, p.y) < 1.25), "grey", 0)
    boats(p, 10)
    mast(p, -13, 0, 11.6, 15.6)
    mast(p, 9.6, 0, 13.4, 16.6)
    for y in (-5.8, 5.8):
        p.wire([(-23.6, y, 4.8), (-23.6, y, 5.7)], "grey", 11, 1)
    p.wire([(22.6, 0, 5.2), (22.6, 0, 7.2)], "grey", 13)
    return p


def hovercraft(view):
    def plan(b, half, bow):
        a = np.linspace(0, np.pi / 2, 10)
        pts = [(-half, b - .8), (-half + .8, b)] + [(half - bow + bow * np.sin(t), b * np.cos(t) ** .75) for t in a]
        return pts + [(x, -y) for x, y in reversed(pts[:-1])]
    skirt = prism(2, plan(12, 28, 13), 0, 4.4, 1.1)
    body = prism(2, plan(10.6, 27.2, 13), 4, 8.6, .1)
    well = grow(prism(2, plan(10.6, 27.2, 13), 0, 60), -1.0)
    body = cut(body, intersect(well, box(-99, 99, -99, 99, 7.8, 99)))
    fins = mirror_y(prism(1, [(-27, 8), (-27.4, 14.6), (-25.6, 14.6), (-21.6, 8)], 8.6, 9.6, .1))
    pods = mirror_y(union(*[prism(1, [(x - 2.2, 7.6), (x - 2.6, 13.2), (x + 2.6, 13.2), (x + 2.0, 7.6)], 6.2, 8.2, .3) for x in (-11.6, 14.4)]))
    rafts = mirror_y(union(*[box(a, a + 2.9, 8.7, 10.0, 8.2, 9.8, .5) for a in (-7.0, -3.2, .6)]))
    cab = intersect(box(17.4, 23.2, -2.8, 2.8, 7, 10.8, .8), ellipsoid((19.4, 0, 7.4), (4.6, 3.6, 3.8)))
    m = dimetric(view, SIZE, CENTRE)
    p = Pen([skirt, body, fins, pods, rafts, cab], view, matrix=m, size=SIZE)
    who = p.who
    p.put(who == 0, "grey", np.digitize(p.z, [1.1, 2.4]) * 1)
    p.put((who == 0) & (p.nz > .5), "grey", 3)
    for x in range(-26, 28, 3):  # fingers of the skirt
        p.put(p.upright(p.x, x, (who == 0) & (p.nz < .5) & (p.z < 1.9)), "grey", 0)
    shell = who == 1
    deck = shell & (p.nz > .7) & (p.z < 8.2)
    white(p, shell)
    side = shell & (np.abs(p.nz) < .6)
    inner = side & (p.z > 7.8) & (p.nx * p.x / 9 + p.ny * p.y < 0)
    p.put(inner, "grey", 5)
    blue = side & (p.z < 5.6)
    p.shade(blue, "cc", 2.8, 1.8, 0, .4)
    p.put(p.level(p.z, 5.5, side), "cc", 1)
    along = np.where(np.abs(p.ny) > .75, p.x, np.arctan2(p.y, p.x - 14) * 11)
    row_of_windows(p, side & ~inner & (p.nx > -.6), along, 5.9, 6.9, -24, 1.9, .95, 99)
    p.put(deck, "grey", 8)
    p.put(deck & between(p.x, -24, 21) & (np.abs(p.y) < 6), "grey", 7)
    for at in (-18, -9, 0, 9, 17):
        p.put(p.seam(at, deck), "grey", 5)
    edge = deck & between(p.x, -24, 21) & (np.abs(np.abs(p.y) - 6) < .2)
    p.put(edge, "grey", 9)
    for x in (-11.6, 14.4):  # shade under the pylons
        p.put(deck & (np.hypot((p.x - x) / 1.6, np.abs(p.y) - 7.2) < 2.1), "grey", 5)
    white(p, who == 2, 9.8)
    p.shade(who == 3, "cc", 2.8, 2.4, 2.2, .6)
    p.put(p.border((who == 3) & (p.nz > .7), "t"), "cc", 6)
    boats(p, 4)
    p.shade(who == 5, "cc", 2.4, 1.8, 1.6, .4)
    pane = (who == 5) & between(p.z, 8.6, 10.2) & (p.nz < .75)
    p.shade(pane, "glass", 1.4, 1.6, .8)
    for x in (-14.6, 11.4):
        for y in (-7.2, 7.2):
            c = np.array([x, y, 13.0])
            near = (y > 0) == (p.view in (1, 2, 3))
            tone = 2 if near else 1
            for a in (.785, 2.356):
                u = np.array([0, np.cos(a), np.sin(a)]) * 3.9
                for shift in (0, 1):
                    p.wire([c - u, c + u], "cc", tone, 3, shift=shift)
                p.wire([c - u * 1.0, c - u * .82], "cc", 6, 3)
                p.wire([c + u * .82, c + u * 1.0], "cc", 6, 3)
            p.wire([c, c + np.array([1.6, 0, -.2])], "cc", 1, 3)
    mast(p, -5.6, -6.4, 7.9, 12.4, 0, 8)
    return p


SHIPS = [oil_tanker, cargo_ship, ferry, hovercraft]
