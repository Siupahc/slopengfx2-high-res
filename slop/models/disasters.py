"""The disaster vehicles for pixelkit: airship, saucers, submarines, fighters, helicopter. x forward, y right, z up.

Everything is built in space except the big saucer (an octagon seen from above, drawn in the plane of the screen) and
the burnt airship, which is traced from the 1x: its holes and scraps follow no shape.
Lamps that blink are palette colours, so they are copied from the 1x afterwards (lamps).
"""
import numpy as np
from aircraft import Body, paint_plate, plate, upright
from pixelkit import BLANK, RAMPS, STEEL, Pen, between, dimetric
from spritekit import blur, box, cut, cyl, ellipsoid, intersect, mirror_y, prism, union

GREY = np.array(RAMPS["grey"])
STEEL = np.array(STEEL)


def turned(matrix, pitch=0.0, roll=0.0):
    """Nose down by pitch, right wing down by roll, in degrees. Body axes stay as they are for the paint."""
    a, b = np.radians((pitch, roll))
    down = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    lean = np.array([[1, 0, 0], [0, np.cos(b), np.sin(b)], [0, -np.sin(b), np.cos(b)]])
    out = matrix.copy()
    out[:, :3] = matrix[:, :3] @ down @ lean
    return out


# --- airship ---
def rolled(f, angle):
    c, s = np.cos(np.radians(angle)), np.sin(np.radians(angle))
    return lambda p: f(np.column_stack([p[:, 0], p[:, 1] * c - p[:, 2] * s, p[:, 1] * s + p[:, 2] * c]))


class Hull(Body):
    """Fuller than an airliner: thickest just before the middle, blunt nose, a tail that stays round to the fins."""

    def __init__(self, tail, nose, r, at):
        self.tail, self.nose, self.r, self.at = tail, nose, r, at

        def f(p):
            x, y, z = p.T
            d = np.hypot(y, z) - self.radius(x)
            return np.maximum(np.maximum(d, x - nose), tail - x) * .5
        self.sdf = f

    def radius(self, x):
        t = np.clip((self.at - x) / (self.at - self.tail), 0, 1)
        u = np.clip((x - self.at) / (self.nose - self.at), 0, 1)
        return self.r * (1 - .86 * t ** 2.1) * np.sqrt(np.maximum(1 - u ** 2.3, 0)) + .02


def airship(pitch, lean, bright, cars, tail=-48.0):
    size = (80, 80)
    hull = Hull(tail, 48, 11.3, 8)
    blade = [(tail + .5, 1), (tail - 2.4, 10.6), (tail + .6, 11.2), (tail + 8, 9.6), (tail + 15, 7), (tail + 20, 4)]
    side = rolled(mirror_y(prism(2, [(x, z) for x, z in blade], -.35, .35, .08)), lean)
    top = rolled(prism(1, blade, -.35, .35, .08), lean)
    low = rolled(prism(1, [(x, -z) for x, z in reversed(blade)], -.35, .35, .08), lean)
    pods = union(*[union(ellipsoid((x, y, z), (2.2, 1.1, 1.3)), box(x - .3, x + .3, y - .25, y + .25, z, z + 4)) for x, y, z in cars])
    p = Pen([hull.sdf, side, top, low, pods], 3, matrix=turned(dimetric(3, size), pitch), size=size)

    skin = p.who == 0
    n = 16  # long flat gores between the girders of the frame
    turn = np.arctan2(p.y, p.z) / (2 * np.pi) * n
    gore = np.floor(turn + .5)
    a = gore * 2 * np.pi / n
    light = -.55 * np.sin(a) + .62 * np.cos(a)  # from the upper right of the screen
    along = (p.x + 48) / 96
    ring = np.floor(p.x / 8) * 8  # tones change at the frames, like the panels of the cover
    tone = 3.1 + bright + 2.5 * light + 4.2 * np.clip((ring + 8 + 48) / 96, 0, 1) ** 1.25
    # Halfway to the next tone, thin strokes along the hull: this takes the place of the checkerboards in the 1x.
    rest = tone - np.floor(tone)
    fine = np.floor(turn * 4 + 80)
    strokes = (fine % 4 == 1) & (((p.x + fine * 3.1) % 8) < 4.4)
    p.put(skin, "grey", np.floor(tone) + np.where(rest > .6, 1, np.where((rest > .25) & strokes, 1, 0)))
    lines = np.zeros_like(skin)
    for k in range(-n, n):
        lines |= skin & (np.roll(gore, -1, 0) > k) & (gore <= k) & np.roll(skin, -1, 0)
        lines |= skin & (np.roll(gore, -1, 0) <= k) & (gore > k) & np.roll(skin, -1, 0)
    p.add(lines & (along > .08), -1)
    for x in range(-40, 47, 8):
        p.add(p.seam(x, skin) & ~lines, -1)
    p.add(p.border(skin, "rt") & (along < .97), -1)  # the upper edge turns away again
    p.put(skin & (p.x > 47.55), "grey", 8 + bright)
    p.put(p.seam(47.55, skin), "grey", 5)

    for who, base in ((1, 9.5 + bright), (2, 5), (3, 3.4)):
        fin = p.who == who
        p.put(fin, "grey", base)
        hinge = fin & (p.x < tail + 4.6)
        p.add(hinge, 1)
        p.add(p.upright(-p.x, -(tail + 4.6), fin) if who == 2 else p.seam(tail + 4.6, fin), -3)
        for at in (tail + 9, tail + 13.5):
            p.add(p.upright(-p.x, -at, fin) if who == 2 else p.seam(at, fin), -1)
        p.add(p.border(fin, "tr"), 1)
        p.add(p.border(fin, "l"), -2)
    p.add(skin & np.roll(p.who == 2, 1, 0) & (p.who == 0), -2)
    p.shade(p.who == 4, "grey", 3, 1.6, 2.4, 0)
    p.put(p.border(p.who == 4, "b"), "grey", 1)
    return p.image()


def enlarge(value, inside, s=2.0):
    """The 1x values at 4x, averaged over the pixels of the sprite only."""
    big, on = np.kron(value * inside, np.ones((4, 4))), np.kron(inside * 1.0, np.ones((4, 4)))
    return blur(big, s) / np.maximum(blur(on, s), 1e-6), blur(on, s * .75)


def island(inside):
    """The largest connected piece: the hull without the scraps around it."""
    label, best = np.zeros(inside.shape, int), (0, 0)
    for k, start in enumerate(zip(*np.where(inside)), 1):
        if label[start]:
            continue
        label[start], todo, n = k, [start], 0
        while todo:
            j, i = todo.pop()
            n += 1
            for a, b in ((j - 1, i), (j + 1, i), (j, i - 1), (j, i + 1)):
                if 0 <= a < inside.shape[0] and 0 <= b < inside.shape[1] and inside[a, b] and not label[a, b]:
                    label[a, b] = k
                    todo.append((a, b))
        best = max(best, (n, k))
    return label == best[1]


def wreck(small):
    """The burnt airship. small: the 1x cell."""
    inside = ~(small == BLANK).all(-1)
    level = np.abs(small[..., :1] - GREY[None, :, 0]).argmin(-1).astype(float)
    tone, cover = enlarge(level, inside, 1.6)
    y, x = np.mgrid[0:320, 0:320]
    main = island(inside)
    cover = np.where((x < 116) & (y < 92), enlarge(level, main, 3.2)[1], enlarge(level, main, 1.7)[1])
    x, y = (x + .5) / 4, (y + .5) / 4
    on = cover > .5
    # Coordinates of the hull: s along its axis, w across it. The back is broken: the nose lies flat.
    axis = np.array([(12, 3), (27, 22), (42, 40), (56, 45.5), (68, 47), (79, 50)], float)
    best, s, w = np.full(x.shape, 1e9), np.zeros(x.shape), np.zeros(x.shape)
    done = 0
    for a, b in zip(axis[:-1], axis[1:]):
        d = b - a
        ln = np.hypot(*d)
        t = ((x - a[0]) * d[0] + (y - a[1]) * d[1]) / ln
        t_ = np.clip(t, 0, ln)
        dist = np.hypot(x - a[0] - d[0] / ln * t_, y - a[1] - d[1] / ln * t_)
        side = np.sign((x - a[0]) * d[1] - (y - a[1]) * d[0])
        near = dist < best
        best = np.where(near, dist, best)
        s, w = np.where(near, done + t_, s), np.where(near, side * dist, w)
        done += ln
    wide = np.interp(s, [0, 20, 45, 60, 85], [5, 8.6, 11, 12, 10])
    v = np.clip(w / wide, -1.2, 1.2)
    hull = np.abs(v) < 1
    bow = s + 3.2 * np.sqrt(np.clip(1 - v ** 2, 0, 1))  # frames bulge towards the nose
    fin = on & (tone > 6) & (s < 24)
    # flat tones with a crisp edge, blackened in long tongues that run back from the holes
    out = np.rint(tone)
    lick = (np.floor(v * 7 + 40) % 3 == 0) & ((bow + np.floor(v * 7) * 2.7) % 9 < 4)
    out = np.where(on & hull & ~fin & lick, out - 1, out)
    frame = on & hull & ~fin & ((bow % 5) < .27)
    girder = on & hull & ~fin & (np.abs((v * 4 + 40.5) % 1 - .5) < .075) & (np.abs(v) < .95)
    out = np.where(girder, out - 1, out)
    out = np.where(frame, out + 1, out)
    # charred rims round the holes, with a light upper lip where the skin curls
    gap = ~on
    under, over = np.roll(gap, 1, 0), np.roll(gap, -1, 0)
    out = np.where(on & over, np.minimum(out, 1.5), out)
    out = np.where(on & under & hull, out + 1, out)
    img = np.empty((320, 320, 3), int)
    img[:] = BLANK
    img[on] = GREY[np.clip(np.rint(out[on]).astype(int), 1, 11)]
    # bare girders across the holes inside the hull
    whole = hull & (s > 22) & (s < 84) & ~on
    rows = np.kron(inside, np.ones((4, 4))) > 0
    closed = whole & (np.cumsum(rows, 0) > 0) & (np.cumsum(rows[::-1], 0)[::-1] > 0) & (np.cumsum(rows, 1) > 0) & (
        np.cumsum(rows[:, ::-1], 1)[:, ::-1] > 0)
    bars = closed & (np.abs(v) < .8) & (((bow % 5) < .3) | (np.abs((v * 4 + 40.5) % 1 - .5) < .075))
    img[bars] = GREY[2]
    # scraps: one leaning shard for every pixel, all alike within a group, with a lit upper edge
    loose = np.zeros((320, 320), bool)
    tones = np.zeros((320, 320), int)
    for j, i in zip(*np.where(inside & ~main)):
        way = 1 if (i // 6 + j // 5) % 2 else -1
        for b in range(4):
            shift_ = int(round((1.5 - b) * .9)) * way
            for a in range(4):
                lone = not (inside[j, max(i - 1, 0)] or inside[j, min(i + 1, 79)])
                if lone and a == (3 if b < 2 else 0):
                    continue
                q = 4 * i + a + shift_
                if 0 <= q < 320 and not on[4 * j + b, q]:
                    loose[4 * j + b, q], tones[4 * j + b, q] = True, level[j, i]
    img[loose] = GREY[np.clip(tones[loose], 1, 14)]
    lip = loose & ~np.roll(loose, 1, 0)
    img[lip] = GREY[np.clip(tones[lip] + 1, 1, 14)]
    foot = loose & ~np.roll(loose, -1, 0) & ~lip
    img[foot] = GREY[np.clip(tones[foot] - 1, 0, 14)]
    return img


# --- submarines: only the tower is above the water ---
def stadium(long, wide, steps=9):
    """Plan with round ends: long is the full length, wide the full width."""
    r, a = wide / 2, np.linspace(-np.pi / 2, np.pi / 2, steps)
    front = [(long / 2 - r * 1.3 + 1.3 * r * np.cos(t), r * np.sin(t)) for t in a]
    return front + [(-x, -y) for x, y in front]


def submarine(view, long, wide, tall, foot, foot_wide, front, rear, lattice):
    size = (48, 48)
    tower = prism(2, stadium(long, wide), 0, tall)
    casing = prism(2, stadium(foot, foot_wide), -.6, .35)
    pit = cyl(2, (long * .06, 0, tall), wide * .23, .5)
    p = Pen([cut(tower, pit), casing], view, matrix=dimetric(view, size), size=size)
    body = p.who == 0
    top = body & (p.nz > .7)
    wall = body & ~top
    face = p.east * .9 + p.south * .25
    p.put(wall, "steel", np.where(face > .72, 4, np.where(face > .3, 3, np.where(face > -.1, 2, np.where(face > -.5, 1, 0)))))
    p.put(top, "steel", 2)
    p.put(p.border(top, "b"), "steel", 5)
    p.put(p.border(top, "t"), "steel", 1)
    well = body & (np.hypot(p.x - long * .06, p.y) < wide * .23 + .05) & (p.z < tall + .01)
    p.put(well, "steel", np.where(p.z < tall - .1, 0, 1))
    # plating: one level seam and a few upright ones, a row of vents near the water line
    p.add(p.level(p.z, tall * .62, wall), -1)
    for at in (-.24, .2):
        p.add(p.upright(p.x, at * long, wall & (np.abs(p.ny) > .8)), -1)
    if tall > 9:
        for k in range(4):
            slot = wall & (np.abs(p.ny) > .8) & between(p.x, -4.4 + 2.2 * k, -3.2 + 2.2 * k) & between(p.z, 1.6, 2.3)
            p.add(slot, -2)
        for z in np.arange(3.2, tall - .6, 1.5):  # rungs
            p.add(wall & (np.abs(p.ny) > .8) & between(p.x, long * .33, long * .33 + 1.1) & between(p.z, z, z + .27), 1)
    deck = p.who == 1
    p.put(deck, "steel", np.where(p.nz > .5, 4, 2))
    p.put(p.border(deck & (p.nz > .5), "b"), "steel", 5)
    p.add(deck & (np.hypot((p.x - long / 2 - 1.6) / 1.5, p.y) < .7), -2)
    near = deck & (np.roll(body, 2, 0) | np.roll(body, 1, 0))
    p.add(near, -1)

    def pole(x, z, tone, thick=2):
        for k in range(thick):
            p.wire([(x, 0, tall - .1), (x, 0, z)], "grey", tone + k, shift=k)
    pole(front[0], front[1], 1)
    way = -1 if view in (1, 3) else 1  # the eye of the periscope looks along the screen like in the 1x
    q = p.project((front[0], 0, front[1]))
    i, j = np.floor(q).astype(int)
    img_eye = [(j + b, i + way * a + (0 if way < 0 else 1)) for b in range(3) for a in range(1, 4)]
    if lattice:
        pole(rear[0], rear[1], 2, 1)
        r = p.project((rear[0], 0, rear[1]))
        m, n = np.floor(r).astype(int)
        for t in range(-9, 10):  # radar: a cross of thin arms with a frame
            for a, b in ((t, t // 2), (t, -(t // 2))):
                if 0 <= n + b + 7 < p.h:
                    for e in (0, 1):
                        p.on[n + b + 7, m + a + e], p.kind[n + b + 7, m + a + e], p.val[n + b + 7, m + a + e] = True, 2, 2
            if abs(t) < 6:
                for a in (-5, 5):
                    p.on[n + 7 + t // 2, m + a], p.kind[n + 7 + t // 2, m + a], p.val[n + 7 + t // 2, m + a] = True, 2, 3
        for b in range(-1, 14):
            p.on[max(n + b, 0), m], p.kind[max(n + b, 0), m], p.val[max(n + b, 0), m] = True, 2, 1
    else:
        pole(rear[0], rear[1], 3)
    for b, a in img_eye:
        if 0 <= b < p.h and 0 <= a < p.w:
            p.on[b, a], p.kind[b, a], p.val[b, a] = True, 2, 2
    return p.image()


def small_sub(view):
    return submarine(view, 8.4, 4.4, 8.4, 11.6, 5.2, (.6, 16.2), (-1.8, 11.4), False)


def large_sub(view):
    return submarine(view, 17.2, 6.4, 13.4, 25, 8.4, (5, 18.2), (-5, 20.4), True)


# --- saucers ---
TEAL = np.array([(40, 96, 120), (76, 132, 156), (116, 172, 192)])


def saucer(lit):
    size = (48, 48)
    disc = intersect(ellipsoid((0, 0, 0), (9.5, 9.5, 1.9)), box(-20, 20, -20, 20, 0, 9))
    keel = union(cyl(2, (0, 0, -.9), 9.5, .9), intersect(ellipsoid((0, 0, -1.8), (8.2, 8.2, 1.4)), box(-20, 20, -20, 20, -9, -1.8)))
    dome = union(ellipsoid((0, 0, 2.0), (2.5, 2.5, 2.5)), cyl(2, (0, 0, 1.6), 3.0, .4, .1))
    p = Pen([disc, keel, dome], 1, matrix=dimetric(1, size), size=size)
    top = p.who == 0
    p.put(top, "steel", np.clip(np.rint(4.6 + 2.4 * p.east + 1.0 * p.nz), 3, 7))
    r = np.hypot(p.x, p.y)
    for k in range(-5, 7):  # radial seams
        at = (k + .5) * np.pi / 6
        ang = np.arctan2(p.x * .7071 + p.y * .7071, -p.x * .7071 + p.y * .7071)
        line = top & (r > 3.4) & (np.abs(np.angle(np.exp(1j * (ang - at)))) * r < .14)
        p.add(line, -1)
    p.add(top & between(r, 6.0, 6.27), -1)
    bottom = p.who == 1
    p.put(bottom, "grey" if not lit else "olive", 1)
    p.put(bottom & (p.z < -1.82), "steel", np.rint(2.4 + 1.4 * p.east))
    p.put(p.border(top, "b"), "steel", 6)
    head = p.who == 2
    p.shade(head, "steel", 5.4, 2.0, 1.4, 0)
    p.put(head & (np.hypot(p.nx - .35, p.ny - .1) < .3) & (p.nz > .6), "steel", 7)
    foot = head & (p.z < 2.05)
    img = p.image()
    # glass round the foot of the dome and portholes in front
    if foot.any():
        img[foot] = np.where((p.east[foot] > 0)[:, None], TEAL[2], TEAL[0])
        img[p.level(p.z, 2.05, head)] = STEEL[1]
    for at in (-54, -20, 20, 54):  # degrees from straight ahead
        q = p.project((7.2 * np.cos(np.radians(at + 45)) * -1, 7.2 * np.sin(np.radians(at + 45)), 1.2))
        i, j = np.rint(q).astype(int)
        img[j - 2:j + 1, i - 2:i + 2] = STEEL[1]
        img[j - 1:j + 1, i - 1:i + 1] = TEAL[0]
        img[j - 1, i] = TEAL[1]
    return img


def mothership(_):
    """An octagon from above, in the coordinates of the 1x cell."""
    y, x = np.mgrid[0:192, 0:192]
    x, y = (x + .5) / 4 - 26.5, (y + .5) / 4
    t = np.tan(np.pi / 8)

    def octagon(u, v):  # 1 on the outline
        u, v = np.abs(u), np.abs(v)
        return np.maximum(np.maximum(u, v), (u + v) / (1 + t))
    img = np.empty((192, 192, 3), int)
    img[:] = BLANK
    ty, rx, ry = 21.6, 16.2, 7.7
    base = octagon(x / 17.5, (y - 26.4) / 8.5)
    deck = octagon(x / rx, (y - ty) / ry)
    # the hull between top and bottom: for every height a slice of its own
    wall = np.zeros(x.shape, bool)
    depth = np.zeros(x.shape)
    for k in np.linspace(0, 1, 41):
        slab = octagon(x / (rx + 1.3 * k), (y - ty - (26.4 - ty) * k) / (ry + .8 * k)) < 1
        depth = np.where(slab & ~wall, k, depth)
        wall |= slab
    wall &= deck >= 1
    brown, dark = np.array((32, 24, 0)), GREY[0]
    side = np.where(x < -6.7 - .9 * depth, -1, np.where(x > 6.7 + .9 * depth, 1, 0))
    img[wall] = GREY[4]
    img[wall & (side < 0)] = brown
    img[wall & (side > 0)] = GREY[2]
    img[wall & (side < 0) & (depth > .82)] = dark
    img[wall & (side > 0) & (depth > .82)] = brown
    img[wall & (side == 0) & (depth > .82)] = GREY[3]
    img[wall & (side == 0) & (depth < .14)] = GREY[5]
    img[wall & (side != 0) & (depth < .14)] = GREY[4]
    img[wall & (side < 0) & (x < -rx + .1)] = GREY[3]
    img[wall & (side > 0) & (x > rx - .1)] = STEEL[4]
    for at in (-6.7, 6.7):  # the two front corners catch the light
        c = wall & (np.abs(x - at - np.sign(at) * .9 * depth) < .16)
        img[c] = STEEL[2]
    for at in (-3.3, 0, 3.3):
        img[wall & (side == 0) & (np.abs(x - at) < .13) & (depth > .14)] = GREY[3]
    for f in (.36, .68):  # panel joints on the slanted walls
        for sgn in (-1, 1):
            at = sgn * (6.7 + (rx - 6.7) * f + 1.0 * depth)
            img[wall & (np.abs(x - at) < .13) & (depth > .14)] = GREY[0] if sgn < 0 else GREY[1]
    slot = wall & (side == 0) & between(depth, .4, .6) & (np.abs(np.abs(x) - 5) < .9)
    img[slot] = GREY[1]

    top = deck < 1
    u, v = x / rx, (y - ty) / ry
    img[top] = STEEL[4]
    img[top & (deck > .955)] = STEEL[2]
    img[top & (deck > .955) & (y < ty - 3) & (np.abs(x) < 7)] = STEEL[2]
    img[top & between(deck, .92, .955)] = STEEL[5]
    # raised arms with the lamp rows: a dark line on the lower side, a light one above
    arm = (np.abs(v) < .2) | (np.abs(u) < .2)
    r = octagon(u, v)
    green = top & (np.abs(u) > .27) & (np.abs(v) > .27) & (r < .87) & (np.hypot(u, v) > .55)
    rim = top & ~green & (np.abs(u) > .23) & (np.abs(v) > .23) & (r < .905) & (np.hypot(u, v) > .505)
    img[rim] = STEEL[3]
    lime = np.array([(124, 200, 76), (144, 224, 92), (180, 240, 132)])
    k = (np.abs(u) + np.abs(v)) * 11
    img[green] = np.where((np.floor(k) % 3 == 0)[..., None], lime[0], lime[1])[green]
    shut = green & ~np.roll(green, 1, 0)
    img[shut] = STEEL[1]
    img[green & np.roll(shut, 1, 0)] = lime[0]
    img[green & ~np.roll(green, -1, 0)] = lime[2]
    mid = green & (np.abs(np.abs(u) - np.abs(v)) < .012)
    img[mid] = lime[0]
    for f in (.5, .75):
        img[top & arm & (r > .4) & (np.abs(np.where(np.abs(u) > np.abs(v), u, v)) - f > 0)
            & (np.abs(np.where(np.abs(u) > np.abs(v), u * rx, v * ry)) - f * np.where(np.abs(u) > np.abs(v), rx, ry) < .25)] = STEEL[3]
    # the red reactor
    q = np.hypot(x / 5.7, (y - ty + .1) / 3.7)
    ring = q < 1
    red = np.array([(60, 0, 0), (92, 0, 0), (128, 0, 0), (160, 0, 0), (196, 0, 0), (224, 0, 0)])
    img[(q < 1.13) & ~ring] = STEEL[2]
    img[(q < 1.13) & ~ring & (y > ty)] = STEEL[5]
    a = np.arctan2((y - ty + .1) / 3.7, x / 5.7)
    seg = np.floor((a + np.pi) / (np.pi / 4)).astype(int) % 8
    img[ring] = red[np.array([3, 2, 3, 4, 4, 4, 5, 4])[seg]][ring]
    inner = ring & (q < .62)
    img[inner] = red[np.array([2, 3, 2, 3, 3, 4, 3, 4])[seg]][inner]
    img[ring & between(q, .62, .68)] = red[1]
    img[ring & (np.abs(np.sin(a * 4)) * q < .05)] = red[1]
    img[ring & ((np.abs(x) < .3) | (np.abs(y - ty + .1) < .2))] = red[0]
    img[q < .24] = STEEL[1]
    img[(q < .24) & (y < ty - .1)] = STEEL[3]
    img[(q > .94) & ring & (y < ty)] = red[1]
    return img


# --- aircraft ---
FIRE = [(224, 0, 0), (252, 136, 0), (252, 208, 0), (252, 232, 60), (252, 252, 128)]


def flame(img, tail, head, wide=3.0, smoke=()):
    """tail: where the fire leaves, head: its white-hot end, in 1x pixels. smoke: puffs."""
    y, x = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    a, b = np.array(tail, float) * 4, np.array(head, float) * 4
    d = b - a
    ln = np.hypot(*d)
    t = ((x + .5 - a[0]) * d[0] + (y + .5 - a[1]) * d[1]) / ln ** 2
    w = np.abs((x + .5 - a[0]) * d[1] - (y + .5 - a[1]) * d[0]) / ln
    half = wide * np.interp(t, [0, .3, .75, 1], [.55, 1, .7, .2])
    on = (t >= 0) & (t <= 1) & (w <= half)
    k = np.clip(np.floor(t * 5 + (w < half * .5) * .9), 0, 4).astype(int)
    img[on] = np.array(FIRE)[k[on]]
    for px, py, r in smoke:
        q = np.hypot(x + .5 - px * 4, (y + .5 - py * 4) * 1.5) < r
        img[q] = GREY[7]
        img[q & ~np.roll(q, -1, 0)] = GREY[4]
    return img


def fighter(_):
    size = (48, 48)
    b = Body(-18, 22, 2.5, 13, 9, 2.0, .1, .7)
    wing = [(0, 9, -11), (2.5, 7, -11), (9.6, -4.2, -11), (11.4, -7.6, -11)]
    tail = [(0, -12, -18), (2, -12.4, -18), (7.6, -17, -21)]
    box_ = mirror_y(box(-13, 7, .4, 2.9, -2.1, .4, .4))
    fins = mirror_y(upright([(-9.5, 1), (-14.8, 6.4), (-17.6, 6.4), (-17, 1)], .28, 2.1))
    rails = mirror_y(box(-10.6, -2.4, 11.0, 11.7, -.4, .3, .1))
    canopy = ellipsoid((9.6, 0, 1.5), (5, 1.35, 1.7))
    pipes = mirror_y(cyl(0, (-18.4, 1.3, -.6), 1.25, 1.6, .2))
    p = Pen([union(b.sdf, box_), plate(wing, -.5, -.02), plate(tail, -.3, -.03, .26), fins, rails, canopy, pipes], 1,
            matrix=turned(dimetric(1, size), 0, 14), size=size)
    body = p.who == 0
    p.shade(body, "grey", 4.3, 1.8, 1.6, .2)
    spine = body & (np.abs(p.y) < .9) & (p.nz > .5)
    p.put(spine, "grey", 7)
    p.put(body & between(np.abs(p.y), .9, 1.25) & (p.nz > .5), "grey", 5)
    for at in (-9, -2, 6, 13.6):
        p.add(p.seam(at, body & (p.nz > .3)), -2)
    p.put(body & (p.x > 19.4), "grey", 2)
    paint_plate(p, 1, wing, 4, rim=2, cuts=(.55,), root=3.6)
    for at in (5, 7.6):
        p.add((p.who == 1) & between(np.abs(p.y), at, at + .27) & (p.nz > .5), -1)
    paint_plate(p, 2, tail, 6, flap=0, rim=2)
    fin = p.who == 3
    p.put(fin, "grey", 2)
    p.put(p.border(fin, "tr"), "grey", 6)
    p.put(fin & (p.z > 5.2), "grey", 7)
    p.shade(p.who == 4, "grey", 4, 1.4, 2, 0)
    glass = p.who == 5
    p.put(glass, "glass", np.where(p.nz > .8, 2, np.where(p.east > .2, 1, 0)))
    p.put(p.seam(9.4, glass), "grey", 5)
    p.put(glass & (np.hypot(p.nx - .1, p.ny - .35) < .22), "glass", 6)
    p.shade(p.who == 6, "grey", 3, 1.2, 1.6, 0)
    p.put((p.who == 6) & (p.nx < -.7), "grey", 0)
    return p.image()


def skyranger(_):
    size = (48, 48)
    b = Body(-14, 17, 2.7, 11, 14, 2.1, .1, .9, .95)
    wing = [(0, 9, -10), (2.6, 7, -10.6), (8.6, 0, -12), (16.8, -9.4, -15)]
    pods = mirror_y(box(-14.2, 3, 2.2, 4.5, -1.0, 1.2, .6))
    fins = mirror_y(prism(1, [(-7.6, 1.2), (-12.6, 7.8), (-16, 7.8), (-14.6, .8)], 3.9, 4.5, .08))
    p = Pen([b.sdf, plate(wing, -.6, .03, .4), pods, fins], 5, matrix=dimetric(5, size), size=size)
    body = p.who == 0
    p.shade(body, "grey", 10.4, 1.6, 2.4, .4)
    p.put(body & between(p.x, 8.8, 13.8) & (p.z > -1.0), "grey", 0)
    screen = body & between(p.x, 9.4, 13) & (p.z > .1)
    p.put(screen, "glass", np.where(p.nz > .75, 1, 0))
    p.put(p.seam(11.2, screen), "grey", 1)
    p.put(body & (p.x > 13.8), "grey", np.where(p.nz > .5, 6, 4))
    p.put(p.border(body, "b") & (p.x > 9), "grey", 3)
    for at in (-7, 1.2, 7):
        p.add(p.seam(at, body), -2)
    door = body & between(p.x, 3, 5.4) & between(p.z, -1.5, .9) & (np.abs(p.ny) > .4)
    p.add(p.border(door), -3)
    paint_plate(p, 1, wing, 10, rim=2, flap=.24, root=6, cuts=(.7,))
    p.put((p.who == 1) & (p.nz < .5), "grey", 4)
    p.shade(p.who == 2, "grey", 9.6, 1.8, 2.6, .3)
    p.put((p.who == 2) & (p.nx > .7), "grey", 2)
    p.add(p.seam(-6, p.who == 2), -2)
    p.put((p.who == 2) & (np.abs(p.ny) > .8) & between(p.x, -13, -7) & between(p.z, -.4, .2), "grey", 5)
    fin = p.who == 3
    p.put(fin, "grey", 2)
    p.put(fin & (p.z > 6.6), "grey", 8)
    p.put(p.border(fin, "tl"), "grey", 7)
    p.add(fin & between(p.x + .7 * p.z, -8.4, -8.1), 2)
    return p.image()


def helicopter(_):
    size = (48, 48)
    cabin_ = prism(1, [(-6, 3.0), (3.4, 3.1), (6, 1.3), (10.4, -.2), (12.2, -1.6), (11.6, -4.0), (-3, -4.0), (-7, -1.4)], -1.9, 1.9, .6)
    glass = union(prism(1, [(-.8, 2.6), (.6, 5.0), (3, 4.9), (5.4, 2.8), (5.4, .4), (-.8, .4)], -1.55, 1.55, .4),
                  prism(1, [(4.2, 1.6), (5.6, 3.1), (7.8, 2.6), (10, .6), (10, -.8), (4.2, -.8)], -1.45, 1.45, .4))
    boom = prism(1, [(-5, 2.9), (-5, -1.6), (-22, 1.3), (-22, 3.1)], -.85, .85, .3)
    fin = union(prism(1, [(-19.4, 2.4), (-23.6, 9.6), (-25.4, 9.6), (-23.4, 1.6)], -.3, .3, .08), box(-24, -22.2, -3.0, 3.0, 2.3, 2.7, .1))
    pods = mirror_y(cyl(0, (-4.0, 2.7, 2.4), 1.55, 4.2, .5))
    hub = union(cyl(2, (-1.6, 0, 5.0), .55, 1.6), box(-5, .2, -1.2, 1.2, 2.4, 4.8, .5))
    stub = box(-3.6, -.6, -5.8, 5.8, -1.7, -1.1, .1)
    arms = mirror_y(union(cyl(0, (-2, 5.2, -2.5), .95, 2.6, .2), cyl(0, (-2, 3.3, -2.5), .95, 2.6, .2)))
    gear = mirror_y(union(cyl(1, (3.2, 2.2, -5), .85, .35, .1), box(2.8, 3.4, 1.4, 2, -4.8, -2.6)))
    gun = union(box(6.4, 7.6, -.35, .35, -4.4, -3.2), box(6, 11, -.18, .18, -4.6, -4.2))
    p = Pen([cabin_, glass, boom, fin, pods, hub, stub, arms, gear, gun], 5, matrix=dimetric(5, size), size=size)
    for who, base in ((0, 4), (2, 4.6), (4, 4.2), (5, 4.6)):
        p.shade(p.who == who, "grey", base, 1.2, 2.0, .2)
    body = p.who == 0
    p.put(body & (p.x > 11), "grey", 7)
    p.add(p.level(p.z, -1.6, body & (np.abs(p.ny) > .8)), -2)
    p.add(p.border(body, "b"), -1)
    for at in (-2.4, 4):
        p.add(p.seam(at, body), -1)
    pane = p.who == 1
    p.put(pane, "steel", np.where(p.nz > .7, 1, 0))
    p.put(pane & (np.abs(p.nz - .75) < .06), "grey", 5)
    for at in (1.8, 4.2, 7.2):
        p.put(p.seam(at, pane), "grey", 4)
    p.put(pane & (p.east > .3) & between(p.x + p.z, 5.6, 6.2), "steel", 4)
    p.put(pane & (p.east > .3) & between(p.x + p.z, 9.2, 9.6), "steel", 4)
    boom_ = p.who == 2
    for at in (-9, -13.4, -18):
        p.add(p.seam(at, boom_), -2)
    f = p.who == 3
    p.put(f, "grey", 4)
    p.put(p.border(f, "tl"), "grey", 6)
    p.put(p.border(f, "r"), "grey", 2)
    p.put((p.who == 4) & (np.abs(p.nx) > .7), "grey", 0)
    p.put(p.who == 6, "grey", np.where(p.nz > .5, 6, 2))
    arm = p.who == 7
    p.shade(arm, "grey", 11.6, 2.2, 2.4, 0)
    p.put(arm & (p.nx > .7), "grey", 2)
    p.add(p.seam(-2.8, arm), -4)
    p.put(p.who == 8, "grey", np.where(np.hypot(p.x - 3.2, p.z + 5) < .4, 5, 1))
    p.put(p.who == 9, "grey", 2)
    for a, b_ in ((-2.2, 2.2),):  # tail rotor, seen from the side
        p.wire([(-23.4, 1, 3.4 + a), (-23.4, 1, 3.4 + b_)], "grey", 1, 1)
        p.wire([(-23.4 + a, 1, 3.4), (-23.4 + b_, 1, 3.4)], "grey", 2, 1)
    return p.image()


def lamps(img, small):
    """Blinking lamps: palette animation needs exactly the colours of the 1x."""
    for c in ((254, 254, 0), (63, 63, 0), (79, 79, 0), (47, 47, 0), (254, 0, 0), (63, 0, 0)):
        for j, i in zip(*np.where((small == c).all(-1))):
            img[4 * j:4 * j + 4, 4 * i:4 * i + 4] = STEEL[0]
            img[4 * j + 1:4 * j + 4, 4 * i:4 * i + 3] = c
    return img


AIRSHIP = [(lambda: airship(0, 0, 0, [(-14, 5.4, -11.4), (9, 5.4, -12.6)])),
           (lambda: airship(17, 50, 1, [(-20, 9.4, -5.6), (6, 10.8, -6.8)]))]
SUBS = [1, 7, 5, 3]
OTHER = [lambda: saucer(True), lambda: saucer(False), *[(lambda v=v: small_sub(v)) for v in SUBS], *[(lambda v=v: large_sub(v)) for v in SUBS],
         lambda: fighter(0), lambda: fighter(0), lambda: mothership(0), lambda: skyranger(0), lambda: helicopter(0), lambda: helicopter(0)]
