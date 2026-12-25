"""Engines of the arctic and tropical climates for pixelkit. Units and rules as in engines.py.

Most are American hood units: a frame with a walkway, a narrow body on it and a cab as wide as the frame. `hood_unit`
builds and paints those from a few numbers. Bogies are upstream's, as for the temperate engines.
"""
import numpy as np
from pixelkit import Pen, between
from spritekit import box, cut, cyl, ellipsoid, intersect, mirror_y, prism, union
from engines import L, W, coach_hull, door, fan, hatch, ring, roof_bands, side_window, surfaces
from steam import buffers, cab_back, fittings, paint_buffers, paint_wheels, rods, rounded, strap, wheels
import upstream

SIDE = {"cc": (4, 3, 1), "yellow": (7.5, 5, 4), "grey": (5, 4, 2), "sand": (4, 3, 2), "silver": (12, 11, 8), "pale": (9, 8, 6)}


def side(p, ramp):
    """Ramp and tone of a flat side. "silver" and "pale" are light parts of the grey ramp."""
    return ("grey" if ramp in ("silver", "pale") else ramp), SIDE[ramp][("light", "mid", "dark").index(p.lit)]


def put_side(p, where, ramp, more=0):
    name, v = side(p, ramp)
    p.put(where, name, max(v + more, 0))


def tones(p, where, ramp, base=None, south=0.0):
    """A body whose surfaces face several ways."""
    name = "grey" if ramp in ("silver", "pale") else ramp
    base = {"cc": 3.0, "yellow": 5.2, "grey": 3.4, "sand": 2.8, "silver": 10.0, "pale": 7.0}[ramp] if base is None else base
    p.shade(where, name, base, 1.4 if ramp == "sand" else 2.0, 1.0 if ramp == "sand" else 1.5, south)


def doors_row(p, where, pitch=1.0):
    """The row of narrow doors along a hood: a dark gap with a light edge, evenly spaced in every view."""
    step = pitch if p.view in (2, 6) else pitch * 2
    for at in np.arange(0, 28, step):
        gap = p.upright(p.x, at, where)
        p.add(gap, -1)
        if p.view in (2, 6):
            p.add(np.roll(gap, 1, 1) & where, 1)


def mesh(p, where, tone=1):
    """Radiator grille: dark, with lighter slats every other row."""
    i, j = p.count(where)
    p.put(where, "grey", np.where((j % 2 == 1) & ~p.border(where, "lr"), tone + 1, max(tone - 1, 0)))


def light(p, face, y, z, r=.5, ramp="grey", value=14):
    d = np.hypot(p.y - y, p.z - z)
    p.put(face & (d < r + .3), "grey", 0)
    p.put(face & (d < r), ramp, value)


def under(p, here, tone=(3, 2, 1)):
    """Tank and gear between the bogies."""
    p.put(here, "grey", np.where(np.abs(p.ny) > .6, tone[("light", "mid", "dark").index(p.lit)], 2))
    p.add(p.border(here & (np.abs(p.ny) > .6), "t"), 1)


def hood_box(x0, x1, half, top, bottom=3.0, slope=None, chamfer=.55):
    body = prism(0, [(-half, bottom), (-half, top - chamfer), (-half + chamfer, top), (half - chamfer, top), (half, top - chamfer), (half, bottom)], x0, x1, .08)
    if slope:  # the front falls from x1 - slope at the top to x1 at mid height
        body = intersect(body, prism(1, [(x0 - 1, bottom - 1), (x0 - 1, top + 2), (x1 - slope, top + 2), (x1 - slope, top), (x1, (top + bottom) / 2 + .3), (x1, bottom - 1)], -9, 9))
    return body


def cab_box(x0, x1, top, half=3.95, bottom=3.0, slope=0, rise=.6):
    r = (rise ** 2 + half ** 2) / (2 * rise)
    shape = intersect(box(x0, x1, -half, half, bottom, top + 2, .1), cyl(0, (13, 0, top + rise - r), r, 60))
    if slope:
        shape = intersect(shape, prism(1, [(x0 - 1, bottom - 1), (x0 - 1, 20), (x1 - slope, 20), (x1 - slope, top + .5), (x1, 5.6), (x1, bottom - 1)], -9, 9))
    return shape


def handrails(p, stretches, z=5.0, tone=None):
    """One thin rail with posts along the walkway that faces us."""
    tone = {"light": 7, "mid": 6, "dark": 4}[p.lit] if tone is None else tone
    if p.flank:
        y = 3.8 * p.flank
        for a, b in stretches:
            for x in np.linspace(a, b, max(int((b - a) / 3.4), 1) + 1):
                p.wire([(x, y, 3.2), (x, y, z)], "grey", max(tone - 2, 0))
            p.wire([(a, y, z), (b, y, z)], "grey", tone)


def hood_unit(view, hoods, cab, sill="yellow", hood="cc", cab_ramp="yellow", cab_roof=None, nose=None, nose_ramp="cc", grilles=(), fans=(),
              vents=(), stacks=(), tank=(10.2, 17), windows=(), front_z=(5.9, 7.5), pilots=None, rails=((.4, 27),), front_lamps=None,
              slope=0, nose_slope=None, extra=None):
    """hoods: (x0, x1, half width, top). cab: (x0, x1, top). nose: like a hood. grilles: (x0, x1, z0, z1) on the sides.
    vents: x0, x1 of dark gratings in the roof.
    windows: the same on the sides of the cab. rails: stretches of handrail on the walkway. front_lamps: y, z, ramp, tone."""
    nothing = box(5, 6, -1, 1, 2, 3)
    parts = [box(0, L, -W, W, 1.95, 3.1, .05), union(*[hood_box(*h) for h in hoods]), cab_box(*cab, slope=slope),
             hood_box(*nose, slope=nose_slope) if nose else nothing,
             union(box(tank[0], tank[1], -3.3, 3.3, .35, 2.0, .3), box(0, L, -1.5, 1.5, .8, 2)),
             union(mirror_y(union(box(0, 1.5, 2.6, W, .5, 2), box(L - 1.5, L, 2.6, W, .5, 2))), box(0, .4, -W, W, .7, 2), box(L - .4, L, -W, W, .7, 2)),
             union(*[cyl(2, (x, 0, z), r, h, .08) for x, z, r, h in stacks]) if stacks else nothing]
    p = Pen(parts, view)
    who = p.who
    # Frame and walkway.
    deck = who == 0
    p.put(deck, "grey", 3 if p.lit != "dark" else 2)
    edge = deck & (np.abs(p.ny) > .7)
    put_side(p, edge, sill)
    p.add(p.border(edge, "t"), 1)
    p.add(p.border(edge, "b"), -2)
    tones(p, deck & (np.abs(p.nx) > .7), sill, south=.6)
    under(p, (who == 4) & between(p.x, tank[0] - .2, tank[1] + .2))
    p.put((who == 4) & ~between(p.x, tank[0] - .2, tank[1] + .2), "grey", 0)
    tones(p, who == 5, pilots or sill, south=.4)
    p.put((who == 5) & (np.abs(p.y) < 2.4), "grey", 1)
    # Hoods.
    high = max(h[3] for h in hoods)
    body = who == 1
    flank = body & (np.abs(p.ny) > .8)
    top = body & (p.nz > .4) & (np.abs(p.nx) < .5)
    ends = body & (np.abs(p.nx) > .7)
    tones(p, body, hood)
    put_side(p, flank, hood)
    doors_row(p, flank)
    p.put(p.level(p.z, high - 1.5, flank), side(p, hood)[0], side(p, hood)[1] + 1)
    p.add(p.border(flank, "b"), -1)
    p.add(top & (p.s < -1.4), -1)
    for a, b, z0, z1 in grilles:
        mesh(p, flank & between(p.x, a, b) & between(p.z, z0, z1))
    for x in np.arange(3, 26, 4.0):
        p.add(p.seam(x, top), -1)
    for a, b in vents:
        grid = top & between(p.x, a, b) & (np.abs(p.y) < 1.45)
        mesh(p, grid)
        p.put(p.border(grid, "rb"), "grey", 4)
    fans_on(p, top, fans)
    p.shade(ends, side(p, hood)[0], {"cc": 2.6, "sand": 2.4}[hood], 2.0)
    outer = ends & ((p.x < 2) | (p.x > 25))
    mesh(p, outer & (np.abs(p.y) < 1.2) & between(p.z, 3.4, 5.4), 2)
    light(p, outer, 0, hoods[0][3] - 1.0, .42)
    if extra:
        extra(p)
    # Cab.
    here = who == 2
    roof = here & (p.nz > .6)
    wall = here & (np.abs(p.ny) > .8)
    tones(p, here, cab_ramp, south=.3)
    ramp, v = side(p, cab_roof or cab_ramp)
    p.put(roof, ramp, np.clip(v + np.array([-2, -1, 0, 1, 2, 1])[np.digitize(p.s, [-3, -1.4, .4, 1.6, 3.2])] + (1 if p.lit == "dark" else 0 if p.lit == "mid" else -1), 0, 15))
    put_side(p, wall, cab_ramp)
    p.add(p.border(wall, "b"), -1)
    p.add(p.level(p.z, cab[2] - .55, wall), -1)
    for w in windows:
        side_window(p, wall, *w)
    face = here & (np.abs(p.nx) > .45) & ~roof & ~wall
    for q in (-1, 1):
        hole = face & between(p.y * q, .35, 3.4) & between(p.z, *front_z)
        p.put(ring(hole, face), "grey", 0)
        p.pane(hole, {1: 3, 5: 3}.get(view, 0))
    # Low nose.
    front = (who == 3) & (p.nx > .4)
    if nose:
        flank = (who == 3) & (np.abs(p.ny) > .8)
        tones(p, who == 3, nose_ramp, south=.5)
        put_side(p, flank, nose_ramp)
        p.add(p.border(flank, "b"), -1)
        p.add(p.upright(p.y, 0, front & (p.z < nose[3] - 1.6)), -1)
    if front_lamps:
        y, z, ramp, value = front_lamps
        for q in ((-1, 1) if y else (1,)):
            light(p, (p.nx > .4) & ((who == 3) | (who == 2)), y * q, z, .45, ramp, value)
    if stacks:
        p.shade(who == 6, "grey", 1.6, 1.8, 1.2)
        p.put((who == 6) & (p.nz > .8), "grey", 0)
    if extra:
        extra(p)
    handrails(p, rails)
    p.ends = ("buffer", "buffer")
    return p


def fans_on(p, top, fans):
    """Round fans in a coloured roof: x and radius."""
    for x, r in fans:
        d = np.hypot(p.x - x, p.y)
        disc = top & (d < r)
        p.put(disc, "grey", 1)
        p.put(disc & p.border(disc, "rb"), "grey", 5)
        p.put(top & (d < r * .4), "grey", 4)


# --- arctic ---
def cs2400(view):
    """CS 2400: yellow cab and frame, blue hood with radiators at the rear."""
    return hood_unit(view, [(1.0, 19.2, 2.4, 7.5)], (18.8, 23, 8.0), nose=(22.8, 25.8, 2.1, 5.7), nose_ramp="yellow",
                     grilles=((1.7, 6.8, 5.2, 7.0), (1.7, 6.8, 3.2, 4.8)), vents=((1.6, 6.9),), fans=((2.9, 1.1), (5.5, 1.1), (12, .9)),
                     windows=((19.5, 20.8, 5.6, 7.2), (21.3, 22.5, 5.6, 7.2)), rails=((.4, 18.6), (23.4, 26.7)), front_lamps=(0, 5.0, "grey", 14))


def centennial(view):
    """Centennial: long dark hood, wide nose of the cowl type, orange frame and rear end."""
    def paint(p):
        rear = (p.who == 1) & (p.x < 1.7)
        tones(p, rear, "yellow", 4.2, .5)
        put_side(p, rear & (np.abs(p.ny) > .8), "yellow")
        mesh(p, rear & (p.nx < -.7) & (np.abs(p.y) < 1.2) & between(p.z, 3.4, 5.4), 2)
        light(p, rear & (p.nx < -.7), 0, 6.6, .42)
        put_side(p, (p.who == 3) & (np.abs(p.ny) > .8), "cc", 1)
        emblem = ((p.who == 2) | (p.who == 3)) & (np.abs(p.ny) > .8) & (np.hypot((p.x - 22.4) / 1.6, (p.z - 4.4) / .6) < 1)
        p.put(emblem, "yellow", 8 if p.lit != "dark" else 6)
        front = (p.who == 3) & (p.nx > .4)
        p.put(front & (np.abs(p.y) > 2.6) & (p.z < 4.8), "yellow", np.where(p.right > 0, 7, 4))
        light(p, front, 0, 5.2, .5, "yellow", 10)
    return hood_unit(view, [(.6, 19.5, 2.6, 7.6)], (19.0, 23.2, 7.9), cab_ramp="cc", cab_roof="grey", nose=(23, 26.6, 3.6, 6.2), nose_slope=.8,
                     grilles=((2.4, 5.4, 6.0, 7.0), (6.4, 18, 6.0, 6.7), (13.4, 18, 4.7, 5.4)), fans=((3.5, 1.1), (6.5, 1.1), (9.5, 1.1), (15, .9)), tank=(9.5, 17.5),
                     windows=((19.7, 20.9, 5.6, 7.2), (21.4, 22.6, 5.6, 7.2)), rails=((.5, 18.6),), extra=paint, front_z=(6.3, 7.4))


def cs4000(view):
    """CS 4000: light blue wide cab, silver frame, two groups of radiators."""
    return hood_unit(view, [(1.0, 18.6, 2.4, 7.4)], (18.0, 23.0, 7.9), sill="silver", cab_ramp="cc", nose=(22.8, 26.6, 3.4, 5.9), nose_slope=1.2, slope=.8,
                     grilles=((2.8, 7.8, 3.6, 6.4), (12.4, 17.4, 3.6, 6.4)), vents=((2.7, 7.9), (12.3, 17.5)), fans=((4, 1.1), (6.6, 1.1), (13.6, 1.1), (16.2, 1.1)),
                     windows=((18.9, 20.2, 5.5, 7.2), (20.8, 22.2, 5.5, 7.2)), rails=((.4, 17.6),), front_lamps=(2.4, 3.8, "yellow", 10), front_z=(6.1, 7.4))


def wills(view):
    """Wills 2-8-0: black boiler with domes, blue cab, blue running board that drops to the cylinders."""
    drivers, lead = (7.6, 11.4, 15.2, 19.0), (23.6,)
    boiler = cyl(0, (13.6, 0, 6.0), 2.75, 7.8)
    smoke = union(cyl(0, (22.6, 0, 5.95), 2.9, 1.9, .12), cyl(0, (24.6, 0, 5.95), 2.3, .3, .1))
    r = (.85 ** 2 + 16) / 1.7
    below = cut(box(-9, 90, -9, 9, 0, 20), cyl(0, (3, 0, 7.75 + .85 - r), r, 40))
    roof = intersect(box(-.2, 6.4, -4, 4, 7.4, 10, .12), cyl(0, (3, 0, 8.0 + .85 - r), r, 10), cut(box(-5, 20, -9, 9, 0, 20), cyl(0, (3, 0, 7.55 + .85 - r), r, 10)))
    cab = cut(box(.5, 6.0, -3.9, 3.9, 2.0, 8.4, .05), box(-5, 5.5, -3.45, 3.45, 2.9, 12), below)
    board = union(prism(1, [(5.8, 3.7), (5.8, 4.25), (21.2, 4.25), (25.4, 2.6), (25.4, 2.05), (21.0, 3.7)], -4, 4, .03), mirror_y(box(20.8, 23.6, 2.5, 3.95, 1.2, 3.3, .3)))
    beam = union(box(25.4, 26.9, -3.8, 3.8, 1.5, 2.6, .05), prism(1, [(26.2, .4), (26.2, 1.6), (26.9, 1.6), (27.4, .4)], -2.8, 2.8))
    chimney = union(cyl(2, (22.8, 0, 8.9), .85, 1.0, .1), cyl(2, (22.8, 0, 9.75), 1.05, .15, .05))
    domes = union(ellipsoid((17.8, 0, 8.4), (1.2, 1.2, 1.3)), ellipsoid((12.8, 0, 8.4), (1.5, 1.25, 1.2)))
    p = Pen([boiler, smoke, cab, roof, board, beam, box(.5, 26, -2.6, 2.6, .7, 3.9), wheels(drivers, 1.55), wheels(lead, .95), chimney, domes,
             ellipsoid((9.0, 0, 8.6), (.6, .6, .8)), buffers(27.1, None, 2.0)], view)
    who, s = p.who, p.side_tone("cc")
    rounded(p, who == 0, "grey", .7, dither=False)
    for at in (8.6, 11.2, 14.4, 17.0, 20.2):
        strap(p, at, who == 0, "grey")
    p.put(p.level(p.z, 6.4, (who == 0) & (np.abs(p.ny) > .8)), "grey", 6 if p.lit != "dark" else 4)
    rounded(p, who == 1, "grey", .7, 2.0, dither=False)
    face = (who == 1) & (p.nx > .6)
    p.shade(face, "grey", 2.0, 1.2, 0)
    p.put(face & (np.abs(np.hypot(p.y, p.z - 5.95) - 1.8) < .16), "grey", 5)
    light(p, face, 0, 5.95, .7, "yellow", 10)
    rounded(p, who == 3, "cc", .75, 1.6, dither=False)
    p.put((who == 3) & (p.nz < .5), "cc", s + 1)
    p.add(p.seam(3.2, who == 3), -1)
    wall = (who == 2) & (np.abs(p.ny) > .7)
    p.shade(who == 2, "cc", 2.6, 2.2)
    p.put(wall, "cc", s)
    p.put(p.border(wall, "b"), "cc", max(s - 1, 0))
    side_window(p, wall, 1.5, 3.1, 5.4, 7.2, ("cc", max(s - 2, 0)))
    side_window(p, wall, 3.6, 5.2, 5.4, 7.2, ("cc", max(s - 2, 0)))
    p.put(p.level(p.z, 4.9, wall), "cc", s + 1)
    p.put((who == 2) & (p.nx > .6) & between(np.abs(p.y), 2.7, 3.6) & between(p.z, 5.8, 7.4), "glass", 3)
    p.put((who == 2) & (p.nz > .6), "grey", 1)
    p.put((who == 2) & (p.nx < -.6) & (p.x > 2), "grey", 0)
    cab_back(p, .5, 2.9, 7.7, 3.45)
    p.shade(who == 4, "cc", 3.2, 1.8, 1.0)
    edge = (who == 4) & (np.abs(p.ny) > .8)
    p.put(edge, "cc", s + 1)
    p.add(p.border(edge, "t"), 1)
    p.shade(who == 5, "grey", 1.6, 1.4, 1.2)
    p.put((who == 5) & (p.nx > .4) & (p.z < 1.6) & (np.floor(p.y * 1.5) % 2 == 0), "grey", 5)
    p.put(who == 6, "grey", 0)
    paint_wheels(p, 7, drivers, 1.55)
    paint_wheels(p, 8, lead, .95)
    fittings(p, 9, (("grey", .6), ("grey", 2.6), ("yellow", 4.5)))
    p.put((who == 9) & (p.nz > .8) & (np.hypot(p.x - 22.8, p.y) < .7), "grey", 0)
    paint_buffers(p, 12)
    rods(p, drivers, 1.55, cylinder=21.4)
    p.own_wheels = True
    return p


def double_ender(view, roof_ramp, stripes, roof_box, slope, lamp, extra=None):
    """Kelling 3100: full width, a sloped cab at both ends, a raised roof with two long grilles."""
    outline = [(0, 1.95), (0, 4.9), (.5, 5.2), (slope, 7.6), (slope + .2, 11), (L - slope - .2, 11), (L - slope, 7.6), (L - .5, 5.2), (L, 4.9), (L, 1.95)]
    x0, x1, half, high = roof_box
    p = Pen([intersect(coach_hull(7.0, 1.95, .8), prism(1, outline, -9, 9, .2)), hood_box(x0, x1, half, high, 6.0), box(9.6, 17.4, -3.2, 3.2, .4, 2.2, .3)], view)
    who, s = p.who, p.side_tone("cc")
    hull, raised = who == 0, who == 1
    flank = hull & (np.abs(p.ny) > .75)
    slant = hull & ~flank & (np.abs(p.nx) > .3)
    tones(p, hull & ~flank & ~slant, roof_ramp)
    tones(p, slant, "cc", south=.3)
    p.put(flank, "cc", s)
    p.put(p.level(p.z, 6.6, flank), "cc", s + 1)
    for a in np.arange(3.9, 22.5, 2.5):  # small windows under the roof
        side_window(p, flank, a, a + 1.4, 5.0, 5.9)
    for ramp, z0, z1, more in stripes:
        band = between(p.z, z0, z1)
        put_side(p, band & flank, ramp, more)
        tones(p, band & slant, ramp, {"grey": 3.4, "silver": 10}[ramp] + more)
    if extra:
        extra(p, slant)
    # Raised roof.
    tones(p, raised, roof_ramp)
    put_side(p, raised & (np.abs(p.ny) > .8), roof_ramp)
    mid = (x0 + x1) / 2
    for a, b in ((x0 + 1, mid - .5), (mid + .5, x1 - 1)):
        grid = raised & (p.nz > .5) & between(p.x, a, b) & (np.abs(p.y) < half - 1.1)
        p.put(grid, "grey", 0)
        for x in np.arange(a + 1, b - .4, 1.0 if view in (2, 6) else 1.5):
            p.put(p.seam(x, grid), "grey", 3)
        p.put(p.border(grid, "rb"), "grey", 4)
    # Cab ends.
    glass = slant & (np.abs(p.y) < 3.5) & between(p.z, 5.5, 7.0)
    p.put(ring(glass, slant), "grey", 0)
    p.pane(glass, 2)
    if view % 2 or view in (0, 4):
        p.put(p.upright(p.y, 0, glass), "grey", 0)
    y, z, ramp, value = lamp
    for q in ((-1, 1) if y else (1,)):
        light(p, slant, y * q, z, .45, ramp, value)
    under(p, who == 2)
    p.ends = ("buffer", "buffer")
    return p


def kelling_a(view):
    def paint(p, slant):
        p.put(slant & between(p.z, 4.0, 5.1), "grey", 1)
    return double_ender(view, "cc", (("grey", 3.0, 3.6, -4), ("silver", 2.3, 3.0, -2)), (3.6, L - 3.6, 3.0, 8.1), 2.8, (0, 4.6, "yellow", 10), paint)


def kelling_t(view):
    return double_ender(view, "pale", (("silver", 3.4, 4.1, -2),), (2.2, L - 2.2, 3.2, 8.0), 2.0, (0, 4.7, "grey", 14))


def swept_body(noses, floor, sweep):
    """A nose that falls back towards the sides, for intersect. Returns it and the position along the middle line.
    Every outline must be convex, so a nose with a step takes two."""
    body = union(*[prism(1, [(-1, floor), (-1, n[0][1])] + n, -9, 9, .4) for n in noses])

    def shaped(q):
        q = q.copy()
        q[:, 0] += sweep * np.minimum(np.abs(q[:, 1]), 4.3) ** 2 * (q[:, 0] > 12)
        return body(q) * .7
    return shaped, lambda p: p.x + sweep * p.y ** 2


def turner_a(view):
    """Turner Turbo: streamlined, windows on two levels, round blue nose, skirts down to the rail."""
    nose = [(21.4, 12), (21.6, 9.4), (24.6, 7.5), (26.3, 6.5), (27.1, 5.0), (27.3, 2.8), (26.6, .6)]
    shaped, along = swept_body([nose], .5, .1)
    low = intersect(union(box(8.5, 18, -4, 4, .5, 12), box(0, 30, -4, 4, 1.7, 12)), union(intersect(coach_hull(7.0, .4, .9, 32), box(-9, 8.6, -9, 9, 0, 20)), coach_hull(6.2, .4, .9, 32)), shaped)
    high = intersect(prism(1, [(7.6, 5), (8.4, 9.6), (20.6, 9.6), (24.2, 6.6), (24.2, 5)], -3.7, 3.7, .3), cyl(0, (13, 0, 1.3), 7.5, 40))
    p = Pen([low, high], view)
    who, s, u = p.who, p.side_tone("cc"), along(p)
    end = (who == 0) & (p.nx < -.6) & (p.x < 1)
    flank = (who == 0) & (np.abs(p.ny) > .7) & (p.nx < .5)
    front = (who == 0) & (u > 20) & ~flank & ~end
    roof_bands(p, (who == 0) & ~flank & ~front & ~end)
    p.put(flank, "cc", s + 1)
    p.shade(front, "cc", 3.6, 2.6, 1.2)
    p.put((flank | front) & (p.z < 1.9), "cc", max(s - 1, 0))
    p.put(p.level(p.z, 1.9, flank), "cc", s + 2)
    for a in np.arange(1.0, 9.5, 1.75):
        side_window(p, flank, a, a + 1.15, 3.4, 6.0)
    p.put(p.level(p.z, 2.9, flank & (p.x < 21)), "cc", max(s - 1, 0))
    door(p, flank, 11.4, 13.4, 2.2, 6.6)
    side_window(p, flank, 11.95, 12.95, 4.0, 6.0)
    for z in (5.0, 3.6):
        slot = flank & between(p.x, 16.2, 20.4) & between(p.z, z, z + .9)
        p.put(slot, "grey", 0)
        p.add(np.roll(p.border(slot, "b"), 1, 0) & flank & ~slot, 1)
    # Upper deck: black roof over a band of glass.
    up = who == 1
    p.shade(up, "grey", 1.2, 1.4, 1.2)
    roof_bands(p, up & (p.nz > .75), length=30, ends=False)
    glass = up & (np.abs(p.ny) > .55)
    p.put(glass, "grey", 0)
    for a in np.arange(8.6, 21, 2.0):
        p.pane(glass & between(p.x, a, a + 1.6) & between(p.z, 6.0, 8.2))
    screen = up & (p.nx > .4) & ~glass
    p.pane(screen & (np.abs(p.y) < 2.9), {5: 3, 6: 3}.get(view, -2))
    if p.end > 0 or p.flank:
        for q in (-1, 1):
            d = np.hypot(p.y - 1.9 * q, p.z - 5.5)
            p.put(front & (d < .8), "cc", max(s - 2, 0))
            p.put(front & (d < .5), "yellow", 10)
    if p.end < 0:
        upstream.gangway(p, end)
    p.ends = ("gangway", None)
    return p


def mjs1000_a(view):
    """MJS 1000: yellow cab in the middle, the same hood on both sides."""
    return hood_unit(view, [(1.0, 12, 2.4, 6.6), (15, 26.0, 2.4, 6.6)], (11.2, 15.8, 8.2), grilles=((1.8, 5.8, 4.5, 5.9), (21.2, 25.2, 4.5, 5.9)), fans=((3.6, 1.2), (23.4, 1.2)),
                     windows=((11.9, 13.1, 5.3, 7.1), (13.8, 15.0, 5.3, 7.1)), stacks=((8.4, 7.0, .7, .7), (18.6, 7.0, .7, .7)), rails=((.4, 10.8), (16.2, 26.6)), tank=(10.4, 16.6),
                     front_z=(6.0, 7.5))


def mjs250_a(view):
    """MJS 250: small shunter, yellow cab behind the middle, long hood in front."""
    return hood_unit(view, [(1.2, 7, 2.3, 6.4), (10, 26.0, 2.3, 6.4)], (6.0, 10.8, 8.2), grilles=((21.6, 25.2, 4.4, 5.7),), fans=((23.4, 1.2),),
                     windows=((6.7, 8.0, 5.2, 7.0), (8.7, 10.0, 5.2, 7.0)), stacks=((14.6, 6.8, .5, .7), (19.4, 6.8, .5, .7)), rails=((.4, 5.6), (11.2, 26.6)), tank=(11, 16),
                     front_z=(5.9, 7.4))


# --- tropical ---
def cs2400_t(view):
    """CS 2400: cab unit with a round blue nose, dark ribbed side, silver stripe."""
    cab = [(21.6, 12), (21.8, 9.0), (23.2, 7.6), (24.3, 5.4), (24.3, 1.9)]
    bonnet = [(24.2, 5.9), (26.0, 5.5), (26.9, 4.4), (27, 1.9)]
    shaped, along = swept_body([cab, bonnet], 1.9, .11)
    p = Pen([intersect(coach_hull(7.6, 1.95, .95, 32), box(0, 30, -9, 9, 0, 20), shaped), box(10, 17.4, -3.2, 3.2, .4, 2.2, .3)], view)
    u, s, hull = along(p), p.side_tone("cc"), p.who == 0
    end = hull & (p.nx < -.6) & (p.x < 1)
    flank = hull & (np.abs(p.ny) > .7)
    front = hull & (u > 21.7) & ~flank & ~end
    roof = hull & ~flank & ~front & ~end
    roof_bands(p, roof, 1)
    for at in (3.2, 6.0):
        fan(p, roof, at, 1.1)
    hatch(p, roof, 9, 19)
    p.put(flank, "cc", s)
    dark = flank & between(p.z, 4.9, 6.9) & (p.x < 17)
    p.put(dark, "cc", max(s - 2, 0))
    p.put(p.border(dark, "b"), "cc", s + 1)
    for a in np.arange(1.2, 16, 2.6):
        mesh(p, flank & between(p.x, a, a + 1.6) & between(p.z, 5.2, 6.6))
    door(p, flank, 17.4, 19.2, 3.8, 7.0)
    side_window(p, flank, 20.0, 21.8, 5.4, 6.9)
    p.shade(front, "cc", 3.8, 2.6, 1.2)
    glass = front & between(p.z, 6.2, 7.5) & (np.abs(p.y) < 3.2) & (u < 24.4)
    p.put(ring(glass, front), "grey", 0)
    p.pane(glass, {5: 3, 6: 3}.get(view, -2))
    if view in (3, 4, 5):
        p.put(p.upright(p.y, 0, glass), "grey", 0)
    light(p, front & (p.nx > .4), 0, 4.8, .5)
    band = (flank | front) & between(p.z, 3.0, 3.8)
    put_side(p, band & flank, "silver")
    p.shade(band & front, "grey", 10, 2.2, 1)
    p.put(p.border(band, "b"), "grey", 6)
    p.put((flank | front) & (p.z < 3.0), "grey", 1)
    under(p, p.who == 1, (5, 4, 2))
    if p.end < 0:
        upstream.gangway(p, end)
    p.ends = ("gangway", None)  # a buffer would show slivers of the Dash beside the round nose
    return p


def centennial_t(view):
    """Centennial: sand hood under a blue roof, blue cab, sand nose."""
    def paint(p):
        s = p.side_tone("cc")
        up = (p.who == 1) & (p.z > 5.9)
        tones(p, up, "cc")
        flank = (p.who == 1) & (np.abs(p.ny) > .8)
        p.put(up & flank, "cc", s + 1)
        p.put(p.level(p.z, 5.9, flank), "cc", max(s - 1, 0))
        fans_on(p, up & (p.nz > .6), ((2.8, 1.2), (5.6, 1.2), (12, .9)))
        light(p, up & (p.nx < -.7), 0, 6.5, .42)
    return hood_unit(view, [(1.0, 18.6, 2.5, 7.4)], (18.0, 22.4, 7.8), sill="cc", hood="sand", cab_ramp="cc", nose=(22.2, 25.4, 2.4, 5.7), nose_ramp="sand", grilles=((2.0, 6.2, 3.7, 5.3),),
                     windows=((18.7, 19.9, 5.4, 7.1), (20.5, 21.7, 5.4, 7.1)), rails=((.4, 17.6), (22.8, 26.7)), extra=paint, front_lamps=(0, 5.0, "grey", 14))


def cs4000_t(view):
    """CS 4000: dark blue all over, raised part in the middle, silver frame and handrails."""
    def paint(p):
        p.put((p.who == 3) & (p.nx > .4) & between(p.z, 3.9, 4.4), "grey", 11)
    p = hood_unit(view, [(1.0, 18.6, 2.4, 6.9), (8.4, 13.4, 2.0, 7.9)], (17.6, 21.6, 8.0), sill="silver", cab_ramp="cc", nose=(21.4, 25.6, 2.6, 5.9),
                  grilles=((2.0, 5.0, 4.4, 5.9),), fans=((3.4, 1.2), (6.4, 1.1), (16, .9)), windows=((18.2, 19.3, 5.5, 7.2), (19.9, 21.0, 5.5, 7.2)), rails=(), extra=paint,
                  front_lamps=(0, 5.2, "grey", 14), pilots="grey")
    handrails(p, ((.4, 17.2), (22, 26.7)), 5.0, {"light": 11, "mid": 9, "dark": 7}[p.lit])
    return p


def turner_t(view):
    """Turner Turbo: dark roof over ribbed blue sides, orange line along the frame, low cab in front."""
    outline = [(-1, 1.95), (-1, 12), (23.6, 12), (23.7, 8.4), (24.5, 7.4), (26.4, 5.2), (27, 4.8), (27, 1.95)]
    p = Pen([intersect(coach_hull(7.5, 1.95, .95), prism(1, outline, -9, 9, .25)), box(9.6, 17.0, -3.2, 3.2, .4, 2.2, .3)], view)
    s, hull = p.side_tone("cc"), p.who == 0
    end = hull & (p.nx < -.6)
    flank = hull & (np.abs(p.ny) > .75)
    front = hull & (p.x > 23.5) & ~flank
    roof = hull & ~end & ~flank & ~front
    roof_bands(p, roof, 1)
    for a in np.arange(2.0, 21, 4.0):
        for q in (-1.3, 1.3):
            grid = roof & between(p.x, a, a + 2.8) & (np.abs(p.y - q) < .75)
            p.put(grid, "grey", 0)
            p.put(p.border(grid, "rb"), "grey", 4)
    p.put(flank, "cc", s)
    upper = flank & (p.z > 6.4) & (p.x < 23.4)
    put_side(p, upper, "grey", -2)
    p.put(p.border(upper, "b"), "grey", 0)
    ribs = flank & between(p.z, 3.2, 6.4) & (p.x < 21.4)
    doors_row(p, ribs)
    p.put(p.level(p.z, 5.9, ribs), "cc", s + 1)
    side_window(p, flank, 21.9, 23.7, 5.1, 6.7)
    p.shade(front, "cc", 3.4, 2.4, 1.0)
    glass = front & between(p.z, 5.4, 7.2) & (np.abs(p.y) < 3.5)
    p.put(ring(glass, front), "grey", 0)
    p.pane(glass, 2)
    if view in (3, 4, 5):
        p.put(p.upright(p.y, 0, glass), "grey", 0)
    light(p, front & (p.nx > .7), 0, 4.2, .5)
    band = between(p.z, 2.3, 3.0)
    p.put(band & flank, "yellow", p.side_tone("yellow"))
    p.shade(band & front, "yellow", 5.4, 2.2)
    p.put((flank | front) & (p.z < 2.3), "grey", 1)
    under(p, p.who == 1)
    if p.end < 0:
        upstream.gangway(p, end)
    p.ends = ("gangway", "buffer")
    return p


def mjs1000_t(view):
    """MJS 1000: plain blue box with a cab at both ends and a light chevron on the side."""
    p = Pen([coach_hull(7.7, 1.95, .95, corner=.5), box(9.6, 17.0, -3.2, 3.2, .4, 2.2, .3)], view)
    s, hull = p.side_tone("cc"), p.who == 0
    roof, flank, end = (a & hull for a in surfaces(p))
    p.put(roof, "cc", np.array([1, 2, 2, 3, 4, 5, 4])[np.digitize(p.s, [-2.6, -1.2, .4, 1.6, 2.4, 3.4])])
    for at in (5.5, 21.5):
        fan(p, roof, at, 1.2)
    for at in (9, 13.5, 18):
        p.add(p.seam(at, roof), -1)
    p.put(flank, "cc", s)
    p.put(flank & (p.z > 7.1), "cc", s + 1)
    p.put(p.level(p.z, 7.1, flank), "cc", max(s - 1, 0))
    p.put(p.level(p.z, 3.6, flank), "cc", s + 1)
    for a, b in ((1.2, 2.9), (L - 2.9, L - 1.2)):
        side_window(p, flank, a, b, 5.0, 6.7)
    door(p, flank, 3.3, 4.7, 2.7, 7.0)
    door(p, flank, L - 4.7, L - 3.3, 2.7, 7.0)
    for k in range(3):
        mesh(p, flank & between(p.x, 12.0 + 3 * k, 14.2 + 3 * k) & between(p.z, 4.6, 6.4))
    q = np.abs(p.z - 4.9)  # the chevron of 1x, behind the first cab
    p.put(flank & between(p.x - q * 1.1, 5.6, 7.3) & (q < 2.1), "grey", 12 if p.lit != "dark" else 9)
    p.shade(end, "cc", 2.8, 2.0)
    p.put((flank | end) & (p.z < 2.7), "grey", 1)
    for g in (-1, 1):
        glass = end & between(p.y * g, .3, 3.3) & between(p.z, 5.2, 7.0)
        p.put(ring(glass, end), "grey", 0)
        p.pane(glass)
        light(p, end, 2.7 * g, 3.5, .45)
    under(p, p.who == 1)
    p.ends = ("buffer", "buffer")
    return p


def mjs250_t(view):
    """MJS 250: grey roof over blue ribbed sides, raised cab roof, red buffer beams, black skirts."""
    r = (.6 ** 2 + 9) / 1.2
    body = intersect(box(.8, 26.2, -3.2, 3.2, 3, 9, .15), cyl(0, (13, 0, 6.7 + .6 - r), r, 40))
    beams = union(box(-.1, .8, -W, W, .9, 2.9, .05), box(26.2, 27.1, -W, W, .9, 2.9, .05))
    p = Pen([body, cab_box(18.0, 22.0, 7.4, 3.6), box(0, L, -W, W, 2.4, 3.1, .05), box(1.0, 26.0, -3.6, 3.6, .7, 2.5, .1), beams,
             union(cyl(2, (23.8, 0, 7.4), .7, .9, .1), cyl(2, (23.8, 0, 8.2), .85, .12, .04))], view)
    s, who = p.side_tone("cc"), p.who
    for k in (0, 1):
        part = who == k
        top, flank = part & (p.nz > .5), part & (np.abs(p.ny) > .7)
        p.put(top, "grey", np.array([2, 3, 4, 5, 7, 5])[np.digitize(p.s, [-2.4, -1, .4, 1.4, 2.6])] + k)
        p.shade(part & ~top & ~flank, "cc", 3.0, 2.0)
        p.put(flank, "cc", s)
        p.put(p.border(flank, "t"), "grey", 6 if p.lit != "dark" else 3)
    flank = (who == 0) & (np.abs(p.ny) > .7)
    doors_row(p, flank & between(p.x, 5, 17.6))
    p.put(p.level(p.z, 5.6, flank), "cc", s + 1)
    mesh(p, flank & between(p.x, 1.6, 4.6) & between(p.z, 3.8, 6.0))
    mesh(p, flank & between(p.x, 23.0, 25.4) & between(p.z, 3.8, 6.0))
    for at in (3.2, 11.5):
        fan(p, (who == 0) & (p.nz > .5), at, 1.1)
    side_window(p, (who == 1) & (np.abs(p.ny) > .7), 18.9, 21.1, 4.9, 6.6)
    ends = (who == 0) & (np.abs(p.nx) > .7)
    mesh(p, ends & (np.abs(p.y) < 1.5) & between(p.z, 3.4, 5.0), 2)
    light(p, ends, 0, 5.9, .5)
    p.shade(who == 2, "grey", 3, 1.4, 1.4)
    put_side(p, (who == 2) & (np.abs(p.ny) > .7), "grey", 1)
    skirt = (who == 3) & (np.abs(p.ny) > .7)
    p.put(who == 3, "grey", 0)
    p.put(skirt & ~p.border(skirt, "b"), "grey", 1)
    for at in np.arange(4, 25, 5.0):
        p.put(p.upright(p.x, at, skirt), "grey", 0)
    p.shade(who == 4, "boat", 1.4, 1.2, .8, .3)
    p.shade(who == 5, "grey", 1.4, 1.8, 1)
    p.put((who == 5) & (p.nz > .8), "grey", 0)
    p.ends = ("buffer", "buffer")
    return p


OVERSEAS = {("arctic", 0): cs2400, ("arctic", 1): centennial, ("arctic", 2): cs4000, ("arctic", 3): wills, ("arctic", 4): kelling_a, ("arctic", 5): turner_a,
            ("arctic", 6): mjs1000_a, ("arctic", 7): mjs250_a, ("tropic", 0): cs2400_t, ("tropic", 1): centennial_t, ("tropic", 2): cs4000_t, ("tropic", 4): kelling_t,
            ("tropic", 5): turner_t, ("tropic", 6): mjs1000_t, ("tropic", 7): mjs250_t}
