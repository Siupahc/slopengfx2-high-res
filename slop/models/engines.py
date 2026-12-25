"""Temperate engines for pixelkit, one function per engine. Measured on the 1x sheets.

x 0 is the tail and 27 the front, y to the right, z up from the rail. In the side view one unit is 4 pixels, so
a quarter is one pixel. Drawing rules are those of upstream's 4x Dash and SH 125 (see CLAUDE.md).
"""
import numpy as np
from pixelkit import CELLS, Pen, between
from spritekit import box, cut, cyl, ellipsoid, intersect, mirror_y, prism, union  # noqa: F401
import upstream

L, W = 27.0, 4.0


def coach_hull(top=8.0, floor=2.0, rise=.95, length=L, corner=.3):
    """Flat sides under a cambered roof. rise is how much higher the middle is than the edges."""
    r = (rise ** 2 + W ** 2) / (2 * rise)
    camber = cyl(0, (length / 2, 0, top + rise - r), r, 60)
    return intersect(box(0, length, -W, W, floor, top + rise + 1, corner), camber)


def surfaces(p):
    """The usual masks: roof, visible flank, visible end."""
    roof = p.on & (p.nz > .6)
    flank = p.on & ~roof & (np.abs(p.nx) < .7)
    return roof, flank, p.on & ~roof & ~flank


def roof_bands(p, where, base=0, length=L, ends=True):
    """Upstream's roof: flat bands along the vehicle with one light line near the edge that faces the light."""
    s = p.s
    if p.view in (3, 4, 7, 0):
        edges, tone = [-2, 0, 1, 2, 3, 3.5], [0, 1, 2, 3, 5, 3, 2]
    elif p.view in (1, 5):
        edges, tone = [-2.5, -1.1, .3, 1.35, 2.05, 2.8, 3.5], [0, 1, 2, 3, 5, 3, 2, 1]
    else:
        edges, tone = [-2, -.6, .8, 1.75, 2.2, 2.65, 3.1, 3.6], [0, 1, 2, 3, 4, 5, 3, 2, 1]
    v = np.array(tone)[np.digitize(s, edges)] + base
    if ends:  # darker towards the ends
        d = np.minimum(p.x, length - p.x)
        v = v - ((d < .5) & (v > base)) - ((d < 1.5) & (v > base + 1) & (s > 0))
    p.put(where, "grey", v)


def fan(p, roof, at, r=1.3):
    """Round extractor fan in the roof."""
    d = np.hypot(p.x - at, p.y)
    disc = roof & (d < r)
    p.put(disc, "grey", 0)
    p.put(disc & p.border(disc, "b"), "grey", 4)
    if p.view in (0, 2, 4, 6):
        p.put(disc & (d < r - .5) & ~p.border(disc, "b"), "grey", 1)


def hatch(p, roof, x0, x1, y0=-1.6, y1=1.6):
    """A flush panel: dark on two sides, one light edge. In the diagonal views only the seams across the roof."""
    where = roof & between(p.x, x0, x1) & between(p.y, y0, y1)
    if p.view % 2:
        for at in (x0, x1):
            p.add(p.seam(at, roof & between(p.y, y0, y1)), -1)
        return
    p.add(where & p.border(where, "lt"), -1)
    p.add(where & p.border(where, "rb"), 1)


def blue_side(p, where, belt, skip=0):
    """Flat blue below a belt line, with upstream's own soft reflections under it and darker rows at the bottom."""
    p.put(where, "cc", p.side_tone("cc"))
    low = where & (p.z < belt)
    if low.any():
        i, j = p.count(low)
        p.add(low, upstream.reflections(p.view, i + skip, j, j.max() + 1))


def door(p, flank, x0, x1, z0, z1, ramp="cc"):
    """A door in a side: a dark gap on the left, a light edge on the right."""
    where = flank & between(p.z, z0, z1)
    p.add(p.upright(p.x, x0, where), -1.3)
    p.add(np.roll(p.upright(p.x, x0, where), 1, 1), 1.2)
    p.add(p.upright(p.x, x1, where), -1.3)
    p.add(np.roll(p.upright(p.x, x1, where), 1, 1), 1.2)


def side_window(p, flank, x0, x1, z0, z1, frame=("grey", 0), shift=0):
    """Pane with a dark frame round it."""
    dz = .25 if p.view in (2, 6) else .33
    dx = .25 if p.view in (2, 6) else .5
    if frame:
        p.put(flank & between(p.x, x0 - dx, x1 + dx) & between(p.z, z0 - dz, z1 + dz), *frame)
    p.pane(flank & between(p.x, x0, x1) & between(p.z, z0, z1), shift)


def grille(p, flank, x0, x1, z0, z1):
    """Louvres: dark with lighter slats, one row apart, in a dark frame."""
    where = flank & between(p.x, x0, x1) & between(p.z, z0, z1)
    p.put(where, "grey", 0)
    i, j = p.count(where)
    inner = where & ~p.border(where, "lr")
    p.put(inner & (j % 2 == 1), "grey", {"light": 3, "mid": 2, "dark": 1}[p.lit])


def end_tone(p, where, ramp="yellow", base=None):
    """Tone of a flat end: bands from left to right, as on the front of the Dash."""
    k = np.digitize(p.right, [-3.4, -1.2, 1.4, 2.6, 3.6])
    if base is None:
        base = {0: 0, 4: 0, 3: 2, 1: -2, 5: -2, 7: 2}.get(p.view, 0)
    p.put(where, ramp, np.array({"yellow": [4, 5, 6, 7, 8, 7] if p.view != 3 else [4, 4, 5, 6, 6, 5], "cc": [1, 2, 3, 4, 5, 4], "grey": [0, 1, 2, 3, 4, 3]}[ramp])[k] + base)


def lamp(p, face, y, z, r=.45, value=14):
    """White lamp in a dark ring."""
    if p.view not in (0, 4):
        r *= 1.12
    d = np.hypot(np.abs(p.y) - y, (p.z - z) * (1 if p.view in (0, 4) else .9))
    p.put(face & (d < r + .28), "yellow", 2)
    p.put(face & (d < r), "grey", value)


def diesel_25(view):
    """SH/Hendry 25: flat ends, orange cantrail, two grilles."""
    p = Pen([coach_hull()], view)
    roof, flank, end = surfaces(p)
    d = np.minimum(p.x, L - p.x)
    roof_bands(p, roof)
    for at in (4.6, 22.4):
        fan(p, roof, at)
    hatch(p, roof, 8.2, 13.2)
    hatch(p, roof, 13.8, 18.8)
    p.put(roof & (d < .7), "yellow", np.array([3, 4, 5, 7, 5])[np.digitize(p.s, [-2.5, 0, 2, 3.4])])
    blue_side(p, flank, 6.6)
    rail = flank & (p.z >= 7.1)
    p.put(rail, "yellow", p.side_tone("yellow"))
    p.add(rail & p.border(rail, "b"), -2)
    p.add(rail & p.border(rail, "t"), 1)
    for a, b in ((.5, 3.2), (L - 3.2, L - .5)):
        side_window(p, flank, a, b, 5.35, 6.9)
    for a, b in ((3.9, 5.8), (L - 5.8, L - 3.9)):
        door(p, flank, a, b, 2.5, 7.1)
        side_window(p, flank, a + .55, b - .4, 5.35, 6.7)
    for a in (7.0, 18.0):
        grille(p, flank, a, a + 2.1, 2.75, 6.2)
    for k in range(3):
        side_window(p, flank, 10.1 + 2.5 * k, 11.9 + 2.5 * k, 5.6, 6.5)
    plate = flank & between(p.x, 12, 15.2) & between(p.z, 3.9, 4.65)
    p.put(plate, "cc", p.side_tone("cc") + 2)
    p.put(plate & (np.floor(p.x * 2) % 2 == 0) & ~p.border(plate, "tb"), "cc", p.side_tone("cc"))
    flat_cab(p, end)
    return p


def flat_cab(p, end, top=8.0):
    """Yellow end: two windscreens, headcode box, white lamps."""
    ay = np.abs(p.y)
    end_tone(p, end)
    sill = end & between(p.z, 4.95, 5.2)
    p.add(sill, 1)
    p.add(end & between(p.z, 4.6, 4.95), -1)
    fr = end & (ay < 3.55) & between(p.z, 5.2, 7.35)
    p.put(fr, "grey", 0)
    for side in (-1, 1):
        p.pane(fr & between(p.y * side, .2, 3.25) & between(p.z, 5.5, 7.1), {1: -3, 5: -3, 3: 0, 7: 0}.get(p.view, 0) * -1)
    code = end & (ay < 1.3) & between(p.z, 3.4, 4.5)
    p.put(code, "grey", 0)
    p.put(code & ~p.border(code) & (np.abs(ay - .55) > .14), "grey", 13)
    lamp(p, end, 2.85, 3.0)


def diesel_37(view):
    """UU/37: bonnets in front of the cabs."""
    side = [(0, 2), (0, 5.95), (.45, 6.4), (2.5, 6.75), (3.5, 9.2), (L - 3.5, 9.2), (L - 2.5, 6.75), (L - .45, 6.4), (L, 5.95), (L, 2)]
    p = Pen([intersect(prism(1, side, -W, W, .25), coach_hull())], view)
    d = np.minimum(p.x, L - p.x)
    ay = np.abs(p.y)
    roof = p.on & (p.nz > .6) & (p.z > 7.6) & (d > 3)
    flank = p.on & ~roof & (np.abs(p.ny) > .3) & (np.abs(p.nx) < .7)
    front = p.on & ~roof & ~flank
    roof_bands(p, roof, ends=False)
    p.add(roof & (d < 3.7) & (p.val > 0), -1)
    for at in (7.0, 20.0):
        fan(p, roof, at)
    hatch(p, roof, 9.2, 13.2)
    hatch(p, roof, 13.8, 17.8)
    blue_side(p, flank, 5.4)
    rail = flank & (p.z >= 7.1) & (d > 6.2)
    p.put(rail, "yellow", p.side_tone("yellow"))
    p.add(rail & p.border(rail, "b"), -2)
    p.add(rail & p.border(rail, "t"), 1)
    for a, b in ((3.75, 5.6), (L - 5.6, L - 3.75)):
        side_window(p, flank, a, b, 5.6, 7.3)
    for at in (6.1, L - 6.1):
        p.add(p.upright(p.x, at, flank & between(p.z, 2.5, 7.4)), -1.3)
        p.add(np.roll(p.upright(p.x, at, flank & between(p.z, 2.5, 7.4)), 1, 1), 1.2)
    for at in (3.2, L - 3.2):
        p.add(p.upright(p.x, at, flank & between(p.z, 2.5, 6.4)), -1.3)
    for a in (7.0, 18.0):
        grille(p, flank, a, a + 2.1, 2.75, 6.2)
    for at in (10.6, 13.5, 16.4):
        p.add(p.upright(p.x, at, flank & between(p.z, 2.5, 7.0)), -1.2)
        p.add(np.roll(p.upright(p.x, at, flank & between(p.z, 2.5, 7.0)), 1, 1), .9)
    # Windscreen over the bonnet.
    screen = front & (p.z > 6.72) & (d > 2)
    end_tone(p, front, "cc", {1: -1, 5: -1, 7: 2, 3: 2}.get(p.view, 0))
    p.put(screen & (ay < 3.6), "grey", 0)
    for side_ in (-1, 1):
        p.pane(screen & between(p.y * side_, .2, 3.3) & between(p.z, 7.05, 8.45), {1: 3, 5: 3}.get(p.view, 0))
    p.put(screen & (p.z > 8.75), "grey", 1)
    # Bonnet: blue on top, yellow in front with doors, disc and lamps.
    face = front & (p.z < 6.3) & (d < 1)
    top = front & ~face & ~screen
    p.add(top & (ay < .2), -1)
    end_tone(p, face)
    doors = face & (ay < 1.7) & between(p.z, 2.8, 5.8)
    p.add(doors & p.border(doors), -2)
    p.add(p.upright(p.y, 0, doors), -2)
    lamp(p, face, 0, 5.55, .42)
    lamp(p, face, 2.85, 3.0)
    return p


def railcar(view):
    """Manley-Morel VT: the Dash of its time. Light window band over blue, yellow driving end, gangway behind."""
    p = Pen([coach_hull(7.75, 1.75, 1.1)], view)
    roof, flank, end = surfaces(p)
    roof_bands(p, roof)
    p.put(roof & (p.x > L - .75), "yellow", np.array([3, 4, 5, 7, 5])[np.digitize(p.s, [-2.5, 0, 2, 3.4])])
    for at in (6, 13.5, 21):
        dome = roof & (np.hypot(p.x - at, p.y) < .6)
        p.put(dome, "grey", 4)
        p.put(dome & p.border(dome, "lb"), "grey", 0)
    blue_side(p, flank, 4)
    band = flank & between(p.z, 4, 7.25)
    grey = {"light": 10, "mid": 10, "dark": 8}[p.lit]
    p.put(band, "grey", grey)
    p.add(flank & (p.z >= 7.5), 1)
    p.add(flank & between(p.z, 7.25, 7.5), -1)
    for a in (1.0, 9.0, 12.5, 16.0, 23.0):
        b = a + (3.0 if a in (9.0, 12.5, 16.0) else 2.75)
        dx = .25 if view in (2, 6) else .5
        p.put(band & between(p.x, a - dx, a) & between(p.z, 4.1, 7.1), "grey", 14 if p.lit != "dark" else 11)
        p.put(band & between(p.x, a - dx, b) & between(p.z, 4.0, 4.4), "grey", 14 if p.lit != "dark" else 11)
        p.pane(flank & between(p.x, a, b) & between(p.z, 4.35, 7.0))
    for a, b in ((5.0, 7.6), (19.4, 22.0)):
        way = flank & between(p.x, a, b) & between(p.z, 2.0, 7.25)
        p.put(way & (p.z >= 4), "grey", grey - 3)
        for q, tone in ((p.border(way, "l"), -1), (p.upright(p.x, (a + b) / 2, way), -1), (p.border(way, "r"), 1)):
            p.put(q & (p.z < 4), "cc", max(p.side_tone("cc") + tone, 0))
            p.put(q & (p.z >= 4), "grey", 3 if tone < 0 else grey + 1)
        for c in (a + .45, (a + b) / 2 + .25):
            slot = way & between(p.x, c, c + (.75 if view in (2, 6) else 1)) & between(p.z, 4.75, 6.75)
            p.put(slot, "glass", 1)
            p.put(slot & (p.z > 6), "glass", 0)
            p.put(slot & p.border(slot, "b"), "glass", 5)
    p.put(flank & (p.x > L - 1), "yellow", p.side_tone("yellow"))
    p.ends = ("gangway", "buffer")
    if p.end > 0:
        flat_cab(p, end)
    else:
        upstream.gangway(p, end)
    return p


def pantograph(p, base, head, z0=8.9, z1=11.9, reach=2.2):
    """Single arm: frame on insulators, arm, and a bow across the track. Drawn over everything."""
    way = 1 if head > base else -1
    if p.view in (0, 4):  # end on: only the bow and the arm behind it
        p.wire([(base, 0, z0), (head, 0, z1)], "grey", 2)
    else:
        p.wire([(base, 0, z0), (head - way * .3, 0, z1 - .3)], "grey", 2, 1)
        p.wire([(base + way * .3, 0, z0), (head, 0, z1 - .3)], "grey", 4, 1)
    for dx, tone in ((0, 7), (way * .8, 5)):
        p.wire([(head + dx, -reach, z1), (head + dx, reach, z1)], "grey", tone, 2 if p.view in (2, 6) else 1)
    p.wire([(head, 0, z1), (head + way * .8, 0, z1)], "grey", 5)


def insulators(p, roof, at, half=1.4):
    """Frame of a pantograph on the roof, with a light insulator at each corner."""
    frame = roof & between(p.x, at - half - .2, at + half + .2) & (np.abs(p.y) < 2.5)
    p.put(frame, "grey", 1)
    p.put(p.border(frame), "grey", 0)
    for x in (at - half, at + half):
        for y in (-2.1, 2.1):
            dot = roof & (np.abs(p.x - x) < .4) & (np.abs(p.y - y) < .45)
            p.put(dot, "grey", 7)
            p.put(dot & p.border(dot, "b"), "grey", 4)


def electric_30(view):
    """SH/30 and SH/40: orange cab roofs, open equipment between them, grey band along the bottom."""
    well = box(4.1, L - 4.1, -9, 9, 8.02, 20)
    gear = union(box(11.2, 15.8, -1.7, 1.7, 7.5, 8.7), box(5.6, 9.2, -1.5, 1.5, 7.5, 8.35), box(L - 9.2, L - 5.6, -1.5, 1.5, 7.5, 8.35))
    p = Pen([cut(coach_hull(), well), gear], view)
    d = np.minimum(p.x, L - p.x)
    main = p.who == 0
    roof, flank, end = (a & main for a in surfaces(p))
    deck = main & between(d, 4.1, 99) & (p.z > 7.95) & ~flank
    p.put(deck, "grey", np.array([0, 1, 2, 2])[np.digitize(p.s, [-2.6, 0, 3])])
    for at in (10.2, 16.8):
        p.put(p.seam(at, deck), "grey", 5)
    top = p.who == 1
    p.put(top, "grey", np.rint(2 + 1.4 * p.nz + 1.2 * p.east))
    ribs = top & (p.nz > .6) & between(p.x, 11.2, 15.8)
    p.put(ribs & (np.floor(p.x / (.5 if view in (2, 6) else .75)) % 2 == 0), "grey", 5)
    for at in (7.4, L - 7.4):
        for x in (at - 1.5, at + 1.5):
            for y in (-1.3, 1.3):
                dot = p.on & (np.abs(p.x - x) < .4) & (np.abs(p.y - y) < .45) & (p.nz > .6) & (d > 4.2)
                p.put(dot, "grey", 7)
    # Cab roofs.
    cab = main & roof & (d <= 4.1)
    p.put(cab, "yellow", np.array([4, 5, 6, 7, 8, 7])[np.digitize(p.s, [-3, -1.4, .4, 1.6, 3.2])] - (view in (3, 7)) * 0)
    p.add(cab & between(d, 3.7, 4.2), -2)
    p.add(cab & (d < .5), 1)
    rise = main & ~roof & ~flank & (p.z > 8) & (d > 3)  # back of the raised cab roof
    p.put(rise, "yellow", 4)
    blue_side(p, flank, 6.8)
    rail = flank & (p.z >= 7.1)
    p.put(rail, "yellow", p.side_tone("yellow"))
    p.add(rail & p.border(rail, "b"), -2)
    band = flank & between(p.z, 2.0, 4.1)
    tone = {"light": 8, "mid": 8, "dark": 4}[p.lit]
    p.put(band, "grey", tone)
    p.put(band & p.border(band, "t"), "grey", tone + 3)
    p.put(band & (p.z < 2.45), "grey", tone - 3)
    # The orange of the ends runs round the corner, with a slanted edge.
    turn = flank & (p.z < 5.2) & (d < 1.0 + (p.z - 2) * -.0 + np.clip(4.6 - p.z, 0, 3) * .75)
    p.put(turn, "yellow", p.side_tone("yellow"))
    p.add(turn & p.border(turn, "tb"), -1)
    for a, b in ((.5, 2.9), (L - 2.9, L - .5)):
        side_window(p, flank, a, b, 5.35, 6.9)
    for a, b in ((3.5, 5.0), (L - 5.0, L - 3.5)):
        p.put(flank & between(p.x, a, b) & between(p.z, 2.0, 4.1), "grey", tone - 2)
        door(p, flank, a, b, 2.2, 7.0)
        side_window(p, flank, a + .45, b - .4, 5.35, 6.7)
    for k in range(4):
        side_window(p, flank, 7.2 + 3.4 * k, 9.4 + 3.4 * k, 5.2, 6.3, ("cc", max(p.side_tone("cc") - 2, 0)))
    # Ends: blue band with one wide windscreen, orange below.
    ay = np.abs(p.y)
    end_tone(p, end)
    strip = end & between(p.z, 5.0, 7.2)
    end_tone(p, strip, "cc")
    p.put(strip & (ay < 3.3) & between(p.z, 5.2, 7.1), "grey", 0)
    p.pane(strip & (ay < 3.05) & between(p.z, 5.45, 6.9), 3 if view in (1, 5) else 0)
    p.add(p.level(p.z, 4.6, end), 1)
    p.add(p.level(p.z, 2.6, end), -2)
    lamp(p, end, 2.85, 3.3)
    pantograph(p, 9.4, 6.6, 8.5, 12.1)
    pantograph(p, L - 9.4, L - 6.6, 8.5, 12.1)
    return p


def nose_hull(points, top=8.0, floor=1.25, rise=.95, plan=None):
    """Coach hull with a sloping front. points: side profile of the nose, from the roof down to the floor."""
    side = [(0, floor), (0, 11)] + list(points)
    shape = intersect(coach_hull(top, floor, rise), prism(1, side, -9, 9, .5))
    if plan:
        shape = intersect(shape, prism(2, plan, -5, 20, .6))
    return shape


PLAN = [(-3, -4), (-3, 4), (21, 4), (24.5, 3.75), (26.6, 3.2), (27, 2.2), (27, -2.2), (26.6, -3.2), (24.5, -3.75), (21, -4)]


SWEEP, TURN = 1.7, 3.2  # how far the edges of the nose lie behind its middle, and how late it turns: flat face, round corners


def swept_hull(profile, view, reach=1.0, floor=1.25, sweep=SWEEP, turn=TURN, edge=.4):
    """Coach hull with a pointed nose, round from above and from the front. profile: middle line, from the roof to the tip
    and back under it. The same profile is pushed back towards the sides, so nothing on the nose is flat.
    reach stretches it: some diagonal 1x noses stick out further than the side view says.
    Returns the shape and a function that gives, for a Pen, the position along the middle line."""
    def along(x, y):
        x = x + sweep * (np.minimum(np.abs(y), W + .3) / W) ** turn  # rays start far outside the train
        return np.where(x > 18, 18 + (x - 18) / reach, x)
    body = prism(1, [(-1, .3), (-1, 11)] + list(profile), -99, 99, edge)

    def nose(p):
        q = p.copy()
        q[:, 0] = np.where(p[:, 0] > 10, along(p[:, 0], p[:, 1]), p[:, 0])
        return body(q) * .62
    long = intersect(box(0, 30, -W, W, .2, 12, .3), coach_hull(8.0, .2, .95, 32))
    under = cut(long, box(-9, 22.3, -9, 9, -9, floor))
    return intersect(under, nose), lambda p: along(p.x, p.y)


def nose_masks(p, u, profile, start):
    """What belongs to the nose (the swept surface) and what is still flank or roof."""
    roof, flank, end = surfaces(p)
    top = np.interp(u, [q[0] for q in profile[:-2]], [q[1] for q in profile[:-2]])
    swept = p.on & (u > start) & ((np.abs(p.z - top) < .45) | (p.nx > .33))
    rear = end & (p.x < 1)
    return roof & ~swept, p.on & ~swept & ~(roof & ~swept) & ~rear, swept, rear


def ring(where, front):
    """The pixels just outside a region: a frame that is one pixel wide everywhere."""
    out = np.zeros_like(where)
    for step, axis in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
        out |= np.roll(where, step, axis)
    return out & front & ~where


def windscreen(p, front, z0, z1, wide, narrow, shift=0):
    """One wide pane with straight edges after the SH 125: a trapezium, narrower at the top."""
    half = wide + (narrow - wide) * (p.z - z0) / (z1 - z0) - np.abs(p.y)
    glass = front & between(p.z, z0, z1) & (half > 0)
    p.put(ring(glass, front), "grey", 0)
    p.pane(glass, shift)


def headlight(p, front, y0, y1, z, high=.42):
    """A low white lamp on each side, set into the nose: the paint round it is darker, not black, or it looks like an eye."""
    if p.view in (1, 7):  # from behind it would be a stray pixel
        return
    if p.view in (2, 6):  # seen from the side only its edge would show
        y0, high, front = y0 - .6, high + .1, front & (p.y * p.flank > 0)
    lamp_ = front & between(np.abs(p.y), y0, y1) & (np.abs(p.z - z) < high)
    p.add(ring(lamp_, front), -2)
    p.put(lamp_, "grey", 14)
    p.put(lamp_ & p.border(lamp_, "b"), "grey", 11)


def asia_star(view):
    """Asia Star, after the Eurostar: black roof, orange nose with a small windscreen, blue below, orange stripe low."""
    nose = [(19.6, 11), (19.9, 9.0), (21.2, 8.5), (22.6, 7.6), (24.0, 6.3), (25.4, 5.2), (26.5, 4.3), (27.1, 3.4), (27.2, 2.6), (26.8, 1.5), (25.8, .3)]
    shape, along = swept_hull(nose, view, {1: 1.15, 7: 1.15, 3: .97, 5: .97}.get(view, 1.0))
    p = Pen([shape], view)
    u = along(p)
    roof, flank, front, end = nose_masks(p, u, nose, 20.4)
    roof_bands(p, roof)
    for at in (11, 15.5):
        hatch(p, roof, at, at + 3)
    insulators(p, roof, 6.4, 1.9)
    s = p.side_tone("cc")
    blue_side(p, flank, 0)
    slots = flank & between(p.x, 4, 16) & between(p.z, 7.1, 7.9)
    p.put(slots, "grey", 0)
    p.put(slots & (np.floor((p.x - 4) / .5) % 4 == 3), "cc", s)
    p.put(flank & (p.x < 4) & (p.z > 7), "cc", s + 1)
    panel = flank & between(p.x, 1.2, 14.6) & between(p.z, 3.7, 6.3)
    p.put(panel, "cc", max(s - 1, 0))
    p.put(p.border(panel, "tl"), "cc", max(s - 2, 0))
    p.put(p.border(panel, "br"), "cc", s + 1)
    stripe = flank & between(p.x, 0, 14.6) & between(p.z, 2.1, 3.05)
    p.put(stripe, "yellow", p.side_tone("yellow"))
    p.add(p.border(stripe, "b"), -2)
    door(p, flank, 15.6, 17.2, 1.8, 7.0)
    side_window(p, flank, 16.1, 16.9, 5.0, 6.4)
    # Nose: orange above a line that sweeps down from the roof edge to the lamps, blue below it.
    y0 = p.side_tone("yellow")
    line = np.interp(u, [17.5, 20.5, 23.5, 25.6, 27], [7.3, 6.6, 4.9, 3.5, 3.1])
    p.shade(front, "cc", 2.6, 2.4, .8)
    rim = flank & (u > 17.5) & (p.z > line)
    p.put(rim, "yellow", y0 + 1)
    p.put(p.border((flank | front) & (p.z > line), "b") & rim, "yellow", y0 - 1)
    hood = front & (p.z > line)
    p.shade(hood, "yellow", 4.0, 3.6, 2.0)
    if view in (1, 2, 3):  # the crease at the corner faces nowhere in particular and came out as dark stitches
        p.val[hood] = np.maximum(p.val[hood], y0)
    if view == 0:  # from behind, 1x shows no orange over the roof
        roof_bands(p, front)
    windscreen(p, front, 5.75, 8.15, 3.0, 2.5, shift={5: 4, 6: 4}.get(view, -4))
    p.put(front & (np.abs(p.y) < 2.95) & between(p.z, 5.0, 5.7), "grey", 1)  # dark cowl right below the windscreen, as in 1x
    headlight(p, front, 1.5, 2.8, 3.95)
    p.put((front | flank) & (p.z < 1.25), "grey", 1)
    if p.end < 0:
        upstream.gangway(p, end)
    p.ends = ("gangway", None)
    pantograph(p, 8.6, 6.4, 9.0, 12.0)
    return p


def tim(view):
    """T.I.M.: grey roof, ribbed grey panel, light blue nose."""
    nose = [(19.3, 11), (19.6, 9.0), (21.0, 8.5), (22.4, 7.6), (26.3, 4.3), (27.1, 3.3), (27.2, 2.6), (26.8, 1.5), (25.8, .3)]  # one slope
    if view in (2, 6):  # from the side: a sharper tip, and a real edge between the face and the flank
        # The outline is the far edge of the face, two pixels higher than the middle, so the slope has to end low.
        nose = [(19.3, 11), (20.0, 8.9), (27.0, 2.7), (27.2, 2.2), (27.1, 1.2), (26.8, .3)]
        shape, along = swept_hull(nose, view, sweep=1.0, turn=6, edge=.1)
    else:
        shape, along = swept_hull(nose, view, 1.15 if view % 2 else 1.0)
    p = Pen([shape], view)
    u = along(p)
    roof, flank, front, end = nose_masks(p, u, nose, 20.2)
    roof_bands(p, roof, 3)
    dark = roof & (p.x < 8.6)
    roof_bands(p, dark)
    p.put(p.seam(8.6, roof), "grey", 1)
    for at in (10.5, 15):
        hatch(p, roof, at, at + 3.4)
    insulators(p, roof, 3.6, 1.8)
    s = p.side_tone("cc")
    g = {"light": 5, "mid": 4, "dark": 3}[p.lit]
    blue_side(p, flank, 0)
    top = flank & (p.z > 7.0)
    p.put(top, "grey", g + 2)
    p.put(p.border(top, "b"), "grey", g)
    p.put(flank & between(p.z, 6.1, 7.0), "cc", s)
    p.put(p.level(p.z, 6.1, flank), "cc", max(s - 1, 0))
    slant = 13.0 + (6.0 - p.z) * .8
    ribs = flank & between(p.z, 2.9, 6.1) & (p.x < slant)
    pitch = 1.0
    k = np.floor(p.x / (pitch / 4 if view in (2, 6) else pitch / 2)).astype(int) % (4 if view in (2, 6) else 2)
    p.put(ribs, "grey", g + np.where(k == 0, 1, np.where(k == (3 if view in (2, 6) else 1), -1, 0)))
    white = flank & between(p.z, 2.9, 6.1) & (p.x >= slant) & (p.x < slant + (.75 if view in (2, 6) else 1))
    p.put(white, "grey", g + 5)
    nose_side = flank & between(p.z, 2.0, 7.0) & (p.x >= slant + .75)
    p.add(nose_side, 1)
    p.put(flank & (p.z < 1.95), "grey", g - 1)
    # Cab: grey hood that ends in a line falling to the nose, blue below it.
    line = np.interp(u, [16.2, 18.5, 23.0, 24.5, 26], [7.0, 5.7, 5.7, 5.9, 6.2])
    p.put(flank & (u > 16.2) & (p.z > line), "grey", g + 2)
    side_window(p, flank, 17.0, 19.2, 6.0, 7.2, None)
    p.shade(front, "cc", 3.6, 3.0, .9)
    p.shade(front & (p.z > line), "grey", 5.0, 3.6, 1.8)
    if view in (2, 6):  # one tone up to the edge: a gradient there reads as a round corner
        low, high_ = (2, 3) if view == 6 else (6, 8)
        p.val[front] = np.where(p.z[front] > line[front], high_, low)
    windscreen(p, front, 6.15, 8.0, 3.1, 2.6, shift={5: 3, 6: 3}.get(view, -3))
    p.put(front & (view != 0) & (np.abs(p.y) < .6) & between(p.z, 8.15 if view in (2, 6) else 8.42, 8.75), "grey", 14)
    headlight(p, front, *((1.9, 2.8, 3.0) if view in (2, 6) else (1.5, 2.9, 3.9)))
    p.put(front & (p.z < 1.8), "grey", 2)
    if p.end < 0:
        upstream.gangway(p, end)
    p.ends = ("gangway", None)
    pantograph(p, 2.2, 4.0, 9.0, 12.0)
    return p


# --- monorail and maglev: skirts down to the beam, no wheels ---
def bullet(x0, length, wide, zc, high, px=2.0, q=3.0):
    """Round nose from x0 on, for intersect: flat round the middle, closing towards the tip."""
    def f(p):
        t = np.maximum(p[:, 0] - x0, 0) / length
        k = (t ** px + (np.abs(p[:, 1]) / wide) ** q + (np.abs(p[:, 2] - zc) / high) ** q) ** (1 / q)
        return (k - 1) * min(wide, length) * .45
    return f


def vents(p, flank, x0, x1, z0, z1):
    """One black slot with a light lower lip, as upstream draws louvres on the SH 125."""
    slot = flank & between(p.x, x0, x1) & between(p.z, z0, z1)
    i, j = p.count(slot)
    p.put(slot, "grey", np.where((j % 2 == 1) & ~p.border(slot, "lrb"), 1, 0))
    p.add(np.roll(p.border(slot, "b"), 1, 0) & flank & (p.kind == 0), 1)


def x2001(view):
    """X2001: black roof, blue sides with louvres and doors, an orange T between two windows at both ends."""
    p = Pen([coach_hull(8.0, 1.0)], view)
    d = np.minimum(p.x, L - p.x)
    ay = np.abs(p.y)
    roof, flank, end = surfaces(p)
    roof_bands(p, roof)
    for at in (4.2, 8.2, L - 8.2, L - 4.2):
        p.add(p.seam(at, roof), -1)
    s, y0 = p.side_tone("cc"), p.side_tone("yellow")
    blue_side(p, flank, 0)
    p.put(flank & (p.z >= 7.2), "cc", s + 1)
    p.put(p.level(p.z, 7.2, flank), "cc", max(s - 1, 0))
    p.put(flank & (p.z < 2.7), "cc", max(s - 2, 0))
    base = flank & (p.z < 1.95)
    p.put(base, "grey", 0)
    stripe = base & between(p.x, 7.5, 19.5)
    p.put(stripe, "yellow", y0 + 1)
    p.put(p.border(stripe, "b"), "yellow", y0 - 1)
    for at in (5.3, L - 5.3):
        door(p, flank, at - .1, at + .15, 2.7, 7.2)
    for a in (6.1, L - 9.3):
        vents(p, flank, a, a + 3.2, 5.9, 6.9)
        vents(p, flank, a, a + 3.2, 3.9, 4.9)
    door(p, flank, 11.2, 13.5, 2.7, 7.2)
    door(p, flank, 13.5, 15.8, 2.7, 7.2)
    side_window(p, flank, 11.8, 13.0, 4.9, 6.5)
    side_window(p, flank, 14.0, 15.2, 4.9, 6.5)
    for a, b in ((1.7, 3.5), (L - 3.5, L - 1.7)):
        side_window(p, flank, a, b, 4.9, 6.8)
    wrap = flank & (d < 1.1) & (p.z > 1.95)
    p.put(wrap, "yellow", y0 + 1)
    p.pane(wrap & between(p.z, 4.6, 6.9), rim=False, dash=False)
    end_tone(p, end)
    for side_ in (-1, 1):
        win = end & between(p.y * side_, .75, 3.75) & between(p.z, 3.75, 7.2)
        p.put(win, "grey", 0)
        p.pane(win & between(p.y * side_, 1.0, 3.5) & between(p.z, 4.05, 6.95))
    grill = end & (ay < 1.9) & between(p.z, 2.7, 3.4)
    p.put(grill, "grey", 1)
    for y in (2.8,):
        lamp(p, end, y, 3.05, .34)
    p.add(p.level(p.z, 2.4, end), -2)
    p.put(end & (p.z < 1.6), "grey", 0)
    p.put(end & (ay < .1) & between(p.z, 3.5, 7.6), "yellow", 7 if p.end * (view != 1) else 4)
    p.ends, p.beam = ("buffer", "buffer"), True
    return p


def millennium(view):
    """Millennium Z1: light rear roof, yellow hoop that runs back along the bottom, all-glass round nose."""
    shape = intersect(coach_hull(8.0, 1.0), bullet(20.6, 6.7, 4.6, 3.2, 6.2, 2.4, 3.2))
    p = Pen([shape], view)
    nose = p.x > 22.0 + np.clip(5.0 - p.z, 0, 9) * .2
    roof = p.on & (p.nz > .6) & (p.z > 7)
    end = p.on & (p.nx < -.6)
    flank = p.on & ~roof & ~end
    roof_bands(p, roof)
    rear = roof & (p.x < 11)
    roof_bands(p, rear, 8)
    for at in (14.5, 18):
        hatch(p, roof & ~nose, at, at + 3)
    s, y0 = p.side_tone("cc"), p.side_tone("yellow")
    p.shade(flank, "cc", 2.9, 2.0 if view % 2 else 2.4, .8)
    side = flank & (p.x < 23)
    p.put(side, "cc", s)
    p.put(side & (p.z > 7.15), "cc", s + 1)
    p.put(side & between(p.z, 3.0, 3.9), "cc", s + 1)
    p.put(p.level(p.z, 3.9, side), "cc", s + 2)
    p.put(side & (p.z < 2.0), "cc", max(s - 1, 0))
    # Windows: a door window, the long saloon window, one behind the hoop.
    for a, b in ((1.0, 2.9), (3.8, 10.6), (12.6, 15.0)):
        side_window(p, flank, a, b, 4.4, 6.8)
    door(p, flank, .6, 3.3, 2.0, 7.1)
    vents(p, flank, 16.2, 22.0, 5.95, 6.85)
    vents(p, flank, 16.2, 22.0, 4.1, 5.0)
    # Hoop, sweeping into the line along the bottom.
    hoop = p.on & ~end & (np.abs(p.x - 11.5 + np.clip(3.4 - p.z, 0, 3) * .8) < .55)
    line_ = flank & (p.z < 1.95) & (p.x < 11)
    p.put(hoop & flank | line_, "yellow", y0 + 1)
    p.put(p.border(line_, "b"), "yellow", y0 - 1)
    p.put(hoop & roof, "yellow", np.array([4, 6, 8, 9, 10, 8])[np.digitize(p.s, [-3, -1.5, 0, 1.2, 3.3])])
    # Glass nose: rounded, so tone follows the surface, with a few light streaks.
    dome = p.on & (p.z > 3.6 + np.clip(24.6 - p.x, 0, 9) * .25) & nose
    p.shade(dome, "glass", 2.2, 3.4, 1.2)
    p.val[dome] = np.clip(p.val[dome], 0, 6)
    sweep = dome & (((p.px + p.py) % 16) < 2) & (np.abs(p.y) < 3.4)
    p.add(sweep, 1)
    p.put(dome & p.border(dome, "lrb") & np.roll(p.on, -1, 0), "cc", max(s - 1, 0))
    if view in (3, 5):
        p.put(p.upright(p.y, 0, dome), "glass", 1)
    p.shade(p.on & (p.x > 25) & (p.z < 1.7), "grey", 1, 1, 1)
    if p.end < 0:
        upstream.gangway(p, end)
    p.ends, p.beam = ("gangway", None), True
    return p


def cab_yellow(p, where, base=5.2):
    p.shade(where, "yellow", base, 2.4, 1.7)
    top = where & (p.nz > .8)
    p.put(top, "yellow", np.array([4, 5, 6, 7, 8, 7])[np.digitize(p.s, [-3, -1.4, .4, 1.6, 3.2])])


def leviathan(view):
    """Lev1: yellow cabs at both ends, blue middle section with three rows of grilles."""
    r = (.9 ** 2 + 16) / 1.8
    cabs = intersect(union(box(0, 5.4, -4, 4, 1, 9.5, .45), box(L - 5.4, L, -4, 4, 1, 9.5, .45)), cyl(0, (13, 0, 7.7 + .9 - r), r, 60))
    middle = prism(0, [(-3.9, 1), (-3.9, 7.7), (-2.9, 8.9), (2.9, 8.9), (3.9, 7.7), (3.9, 1)], 5.4, L - 5.4, .15)
    p = Pen([cabs, middle], view)
    d = np.minimum(p.x, L - p.x)
    ay = np.abs(p.y)
    cab, mid = p.who == 0, p.who == 1
    s, y0 = p.side_tone("cc"), p.side_tone("yellow")
    flank = (np.abs(p.ny) > .8) & (np.abs(p.nx) < .7)
    # Middle.
    p.shade(mid, "cc", 3.2, 1.7, 1.2)
    p.put(mid & flank, "cc", s)
    p.put(mid & flank & (p.z < 1.9), "cc", max(s - 2, 0))
    p.put(p.level(p.z, 7.62, mid), "cc", s + 2)
    for a, b in ((8.9, 13.0), (14.0, 18.1)):
        for z in (6.2, 4.4, 2.6):
            vents(p, mid & flank, a, b, z, z + 1.0)
    for a in (7.4, L - 7.4):
        p.put(p.upright(p.x, a, mid & flank & (p.z > 1.9)), "cc", s + 1)
        p.put(np.roll(p.upright(p.x, a, mid & flank & (p.z > 1.9)), -1, 1), "cc", max(s - 1, 0))
    for side_ in (-1, 1):  # roof grids, from dark to light along the vehicle
        grid = mid & (p.nz > .8) & between(p.x, 9.6, 17.4) & (np.abs(p.y - 2.1 * side_) < .5)
        p.put(grid, "grey", np.floor((p.x - 9.6) / 1.3) + 2)
        p.put(grid & (np.floor(p.x / (.5 if view in (2, 6) else 1)) % 2 == 0), "grey", 0)
    p.add(mid & (p.nz > .8) & (ay < 1.0) & p.border(mid & (p.nz > .8) & (ay < 1.0) & between(p.x, 9, 18)), 1)
    # Cabs.
    cab_yellow(p, cab)
    side = cab & flank
    p.put(side, "yellow", y0 + .4)
    p.put(side & (p.z < 2.0), "yellow", y0 - 2)
    p.put(cab & (d > 4.9), "yellow", 2)
    p.put(side & between(d, 4.4, 4.9), "yellow", y0 + 2)
    for a, b in ((.9, 3.7), (L - 3.7, L - .9)):
        side_window(p, side, a, b, 3.9, 6.5)
    face = cab & (np.abs(p.nx) > .7) & (d < .6)
    end_tone(p, face)
    p.add(face & (p.z < 3.2), -2)
    for side_ in (-1, 1):
        win = face & between(p.y * side_, .45, 3.35) & between(p.z, 3.5, 6.6)
        p.put(win, "grey", 0)
        p.pane(win & between(p.y * side_, .7, 3.1) & between(p.z, 3.8, 6.35))
    spot = cab & (d < .55) & (np.abs(p.y) > 2.7) & between(p.z, 1.9, 2.8)
    p.put(spot, "grey", 14)
    p.put(cab & (d < .8) & (p.z < 1.5), "grey", 0)
    p.ends, p.beam = ("buffer", "buffer"), True
    return p


def cyclops(view):
    """Lev2: like Lev1, with sloping cabs and one large windscreen."""
    side_ = [(.2, 1), (0, 3.4), (.9, 4.9), (3.4, 9.6), (L - 3.4, 9.6), (L - .9, 4.9), (L, 3.4), (L - .2, 1)]
    r = (.9 ** 2 + 16) / 1.8
    both = intersect(prism(1, side_, -4, 4, .35), cyl(0, (13, 0, 7.7 + .9 - r), r, 60))
    cabs = intersect(both, union(box(-1, 7, -9, 9, -1, 20), box(L - 7, 30, -9, 9, -1, 20)))
    middle = prism(0, [(-3.9, 1), (-3.9, 7.5), (-3.0, 8.35), (3.0, 8.35), (3.9, 7.5), (3.9, 1)], 7, L - 7, .15)
    p = Pen([cabs, middle], view)
    d = np.minimum(p.x, L - p.x)
    cab, mid = p.who == 0, p.who == 1
    s, y0 = p.side_tone("cc"), p.side_tone("yellow")
    flank = (np.abs(p.ny) > .8) & (np.abs(p.nx) < .7)
    p.shade(mid, "cc", 3.2, 1.7, 1.2)
    p.put(mid & flank, "cc", s)
    p.put(p.level(p.z, 7.45, mid), "cc", s + 2)
    for z in (5.7, 3.9, 2.4):
        vents(p, mid & flank, 10.6, L - 10.6, z, z + .95)
    p.put(p.upright(p.x, 9.6, mid & flank), "cc", s + 1)
    p.put(p.upright(p.x, L - 9.6, mid & flank), "cc", max(s - 1, 0))
    for q in (-1, 1):
        grid = mid & (p.nz > .8) & between(p.x, 9.6, 17.4) & (np.abs(p.y - 2.1 * q) < .5)
        p.put(grid, "grey", np.floor((p.x - 9.6) / 1.3) + 2)
        p.put(grid & (np.floor(p.x / (.5 if view in (2, 6) else 1)) % 2 == 0), "grey", 0)
    base = mid & flank & (p.z < 1.9)
    p.put(base, "yellow", y0 + 1)
    p.put(p.border(base, "b"), "yellow", y0 - 1)
    cab_yellow(p, cab)
    side = cab & flank
    p.put(side, "yellow", y0 + .4)
    p.put(side & (p.z < 1.9), "yellow", y0 - 2)
    p.put(cab & (d > 6.5), "yellow", 2)
    p.put(cab & flank & between(d, 6.0, 6.5), "yellow", y0 + 2)
    p.add(cab & (p.nz > .7) & between(d, 5.7, 6.5), 1)
    lean = np.interp(p.z, [3.5, 6.0], [1.9, 3.3])
    trap = side & between(p.z, 3.7, 6.3) & (d > lean - .3) & (d < 5.9)
    p.put(trap, "grey", 0)
    p.pane(side & between(p.z, 4.0, 6.05) & (d > lean) & (d < 5.6))
    slope = cab & (np.abs(p.nx) > .4) & ~side
    ring = slope & (np.abs(p.y) < 3.35) & between(p.z, 3.9, 7.7)
    p.put(ring, "grey", 0)
    p.pane(slope & (np.abs(p.y) < 3.1) & between(p.z, 4.15, 7.45), {1: 2, 5: 2}.get(view, -2))
    face = cab & (np.abs(p.nx) > .8) & (p.z < 3.7)
    end_tone(p, face)
    p.add(face & (p.z < 2.3), -2)
    lamp(p, face, 2.9, 2.9)
    p.put(cab & (d < .8) & (p.z < 1.4), "grey", 0)
    p.ends, p.beam = ("buffer", "buffer") if view % 2 == 0 else (None, None), True
    return p


def pegasus(view):
    """Lev3: wedge with a glass nose between two yellow lines."""
    nose = [(18.6, 11), (18.8, 8.9), (22.5, 7.4), (25.2, 4.9), (26.8, 2.6), (27, 1.7), (26.8, 1.0)]
    side_ = [(0, 1.0), (0, 11)] + nose
    shape = intersect(coach_hull(7.8, 1.0, 1.0), prism(1, side_, -9, 9, .4))
    p = Pen([shape], view)
    ay = np.abs(p.y)
    end = p.on & (p.nx < -.6)
    flank = p.on & ~end & (np.abs(p.ny) > .72)
    top = p.on & ~end & ~flank
    roof_bands(p, top)
    s, y0 = p.side_tone("cc"), p.side_tone("yellow")
    p.put(flank, "cc", s)
    p.put(p.level(p.z, 6.95, flank & (p.x < 21)), "cc", s + 1)
    p.put(flank & (p.z < 3.0), "cc", max(s - 1, 0))
    p.put(flank & between(p.z, 4.9, 5.6) & (p.x > 11.6), "cc", s + 1)
    for z in (5.75, 4.05, 2.35):
        vents(p, flank, 4.0, 11.2, z, z + .95)
    shoulder = top & (ay > 3.35) & (p.x > 4)
    p.put(shoulder, "cc", np.where(p.s > 0, 5, 1) if view in (0, 4) else s + 1)
    glass = top & (p.x > 15) & (ay < 2.6) & (p.z > 2.4)
    p.shade(glass, "glass", 2.6, 2.6, .3)
    p.val[glass] = np.clip(p.val[glass] + np.where(p.s[glass] > 1.2, 1, np.where(p.s[glass] < -1.2, -1, 0)), 0, 6)
    p.put(p.seam(15, top & (ay < 2.6)), "grey", 5)
    for at in (18.6, 22.5):
        p.put(p.seam(at, glass), "glass", 0)
    p.add(glass & ((p.px + p.py) % 14 < 2), 1)
    for q in (-1, 1):
        rail = top & (p.x > 4) & (np.abs(p.y - 3.0 * q) < .42)
        lit = p.s * 1 > 0
        p.put(rail, "yellow", np.where(lit, 8, 6) - (view == 5) * 1)
        p.put(rail & (np.floor(p.x / 3) % 3 == 1), "yellow", np.where(lit, 9, 7))
    tip = top & (p.x > 4) & (p.z <= 2.4)
    p.shade(tip, "yellow", 5, 2, .5)
    base = flank & (p.z < 1.95)
    p.put(base, "yellow", y0 + 1)
    p.put(p.border(base, "b"), "yellow", y0 - 1)
    p.put(top & (np.hypot(ay - 1.7, (p.z - 2.45) * 1.0) < .5) & (p.x > 25), "grey", 14)
    if p.end < 0:
        upstream.gangway(p, end)
    p.ends, p.beam = ("gangway", None), True
    return p


def chimaera(view):
    """Lev4: light grey shell with dark hoops, a blue wave along the side and an orange line at the bottom."""
    nose = [(20.6, 11), (20.8, 9.2), (23.6, 7.5), (25.8, 4.9), (27, 3.1), (27, 1.8), (26.4, 1.0)]
    p = Pen([nose_hull(nose, 8.0, 1.0, .95, PLAN)], view)
    ay = np.abs(p.y)
    end = p.on & (p.nx < -.6)
    roof = p.on & (p.nz > .6) & (p.x < 21)
    flank = p.on & ~end & ~roof & (np.abs(p.ny) > .55)
    front = p.on & ~end & ~roof & ~flank
    roof_bands(p, roof, 8, ends=True)
    g = {"light": 10, "mid": 9, "dark": 6}[p.lit]
    p.put(flank, "grey", g)
    p.put(flank & (p.z > 7.2), "grey", g + 2)
    p.put(flank & (p.z < 2.6), "grey", g - 1)
    p.shade(front, "grey", 7.5, 3.2, 1.6)
    s = p.side_tone("cc")
    lower = np.where(p.x < 6.5, 2.3, np.where(p.x < 8, 2.3 + (p.x - 6.5) * 1.1, 4.0))
    wave = flank & (p.flank != 0) & (p.z > lower) & (p.z < 7.1) & (p.x < 23.4 - (p.z - 4.0) * .75)
    p.put(wave, "cc", s)
    streak = wave & (((p.x - p.z * 1.1 + 40) % 9.3) < 1.5) & (p.z > 4)
    p.put(streak, "cc", s + 2)
    p.put(wave & (((p.x - p.z * 1.1 + 38.2) % 9.3) < 1.0) & (p.z > 4), "cc", s + 1)
    p.put(wave & (p.z < 4), "cc", s + 1)
    p.put(p.border(wave, "t"), "cc", max(s - 1, 0))
    p.put(p.border(wave, "b"), "cc", max(s - 1, 0))
    shine = flank & ~wave & (((p.x - p.z * 1.1 + 40) % 9.3) < 1.5) & (p.z < 4)
    p.add(shine, 2)
    base = flank & (p.z < 1.95) & (p.x < 14.4)
    y0 = p.side_tone("yellow")
    p.put(base, "yellow", y0 + 1)
    p.put(p.border(base, "b"), "yellow", y0 - 1)
    for at in (8.5, 18.5):
        hoop = p.on & ~end & (np.abs(p.x - at) < .5)
        p.put(hoop & flank, "grey", {"light": 3, "mid": 3, "dark": 1}[p.lit])
        p.put(hoop & ~flank, "grey", np.where(p.s > 0, 5, 3))
        p.add(hoop & p.border(hoop, "r"), -1)
    front = front & (p.nx > .3)
    ring = front & (ay < 3.2) & between(p.z, 4.7, 8.4) & (p.x > 21)
    p.put(ring, "grey", 1)
    p.pane(front & (ay < 2.95) & between(p.z, 4.95, 8.15) & (p.x > 21.2), {5: 2, 6: 2}.get(view, -2))
    p.put(front & (np.hypot(ay - 2.0, p.z - 3.0) < .5), "grey", 14)
    p.put(front & (np.hypot(ay - 2.0, p.z - 3.0) < .8) & (p.val != 14), "grey", 3)
    p.put(front & (p.z < 1.7), "grey", 2)
    if p.end < 0:
        upstream.gangway(p, end)
    p.ends, p.beam = ("gangway", None), True
    return p


def finish(p):
    """Picture of an engine on upstream's own bogies, or on the skirts of upstream's 4x monorail coaches."""
    img = p.image()
    if getattr(p, "own_wheels", False):
        return img
    if getattr(p, "beam", False):
        return upstream.stand(p, img, 0, upstream.MONO)
    return upstream.stand(p, img)


ENGINES = {("rail", 3): diesel_25, ("rail", 4): diesel_37, ("rail", 5): electric_30, ("rail", 7): railcar,
           ("rail", 9): asia_star, ("rail", 10): tim, ("mono", 0): x2001, ("mono", 1): millennium,
           ("maglev", 0): leviathan, ("maglev", 1): cyclops, ("maglev", 2): pegasus, ("maglev", 3): chimaera}
