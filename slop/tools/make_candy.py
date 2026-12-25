#!/usr/bin/env python3
"""Draws the nine Toyland trees at 4x, the only trees that upstream has not (63 sprites, in four versions).

Outlines are exact shapes (cones, cylinders, a sphere seen from 30 degrees) measured on upstream's flat 1x mask sheet. Colours, light
and snow come from the 1x sprites, per material: each 4x pixel takes the mean of the 1x pixels of its own material around it, so
edges stay crisp and light stays the same. Only the mushrooms and the bitten lollies keep an outline traced from the 1x.
Usage: make_candy.py [--board OUT.png [ROW...]]
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.interpolate import PchipInterpolator

TREES = Path(__file__).resolve().parents[2] / "graphics/trees"
W, H, Z = 35, 80, 4
BLUE, WHITE = (0, 0, 255), (255, 255, 255)
X, Y = np.meshgrid((np.arange(W * Z) + .5) / Z, (np.arange(H * Z) + .5) / Z)      # in 1x pixels
x1, y1 = np.meshgrid(np.arange(W) + .5, np.arange(H) + .5)
SHEETS = ["toyland_trees", "toyland_trees_nocc", "toyland_trees_nocc_snow"]      # upstream uses no other
CANDY = (9, 11)
GRAINY = range(17, 31)      # materials that have a grain in the 1x: mushroom, leaves, wood
STICK, RIB, POLE, INNER_TOP, INNER = 8, 12, 13, 12, 13


class Cell:
    """The materials of one sprite: numbers of upstream's flat mask sheet, 0 is nothing."""

    def __init__(self, flat):
        self.flat = flat
        self.mat = np.zeros((H * Z, W * Z), int)
        self.shade = np.ones(self.mat.shape)
        self.space = {}     # material -> (coordinates in which light is smooth, how far along each)

    def pick(self, *names):
        """The material of these that this stage has: leaves turn brown, paint turns dark."""
        return max(names, key=lambda n: (self.flat == n).sum())

    def put(self, where, name, shade=1.):
        if not isinstance(name, int):
            name = self.pick(*name)
        self.mat[where], self.shade[where] = name, np.broadcast_to(shade, where.shape)[where]
        return name

    def smooth(self, name, coords, sigma):
        self.space[name] = (coords, sigma)


def ellipse(cx, cy, rx, ry, x=X, y=Y):
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1


def pointed(cx, top, cy, rx, ry, x=X, y=Y):
    """A cone from its tip to an ellipse, tip above or below it. Gives the mask and the angle round the axis (0 in front)."""
    d = cy - top
    ty, tx = cy - ry * ry / d, rx * np.sqrt(max(1 - (ry / d) ** 2, 0))
    k = (y - top) / (ty - top)
    mask = (k >= 0) & (k <= 1) & (np.abs(x - cx) <= tx * k) | ellipse(cx, cy, rx, ry, x, y)
    u, v = (x - cx) / rx, (y - top) / ry        # the line from the tip through the pixel, to the near side of the base
    e = d / ry
    a, b, c = u * u + v * v, -2 * v * e, e * e - 1
    t = (-b + np.sqrt(np.maximum(b * b - 4 * a * c, 0))) / np.maximum(2 * a, 1e-9)
    return mask, np.arctan2(u * t, v * t - e)


def drum(c, cx, top, bottom, rx, ry, side, lid):
    """An upright cylinder: its side, then its top."""
    c.put((np.abs(X - cx) <= rx) & (Y >= top) & (Y <= bottom) | ellipse(cx, bottom, rx, ry), side)
    if lid is not None:
        c.put(ellipse(cx, top, rx, ry), lid)


def column(c, cx, top, bottom, half=2.5, wood=(28,), lid=None):
    drum(c, cx, top, bottom, half, half * .55, wood, lid)
    c.smooth(c.pick(*wood), lambda x, y: (x, y), (.55, 5))


def stick(c, cx, top, bottom=74.6):
    """Three pixels wide, with a round end."""
    c.put((np.abs(X - cx) <= 1.5) & (Y >= top) & (Y <= bottom - .8) | ellipse(cx, bottom - .8, 1.5, .8), STICK)
    c.smooth(STICK, lambda x, y: (x, y), (.55, 5))


def pole(c, cx, top, bottom):
    d = (X - cx) * Z
    c.put((np.abs(d) < 2) & (Y >= top) & (Y <= bottom), POLE, np.select([d < -1, d < 0, d < 1], [.92, 1.1, 1.], .8))


def strokes(c, lines, name, half=.36):
    """Thin round bars, lit from above."""
    for px, py in lines:
        best, side = np.full(X.shape, 9.), np.zeros(X.shape)
        for ax, ay, bx, by in zip(px, py, px[1:], py[1:]):
            dx, dy = bx - ax, by - ay
            n = dx * dx + dy * dy
            t = np.clip(((X - ax) * dx + (Y - ay) * dy) / max(n, 1e-9), 0, 1)
            ox, oy = X - ax - t * dx, Y - ay - t * dy
            d = np.hypot(ox, oy)
            near = d < best
            best[near], side[near] = d[near], (oy - ox * .3)[near]
        c.put(best <= half, name, np.where(side > .12, .84, 1.06))


def spread(flat, sigma):
    """Traces the materials of the 1x: every one gets a smooth outline."""
    names = np.unique(flat)
    big = [ndimage.gaussian_filter(np.kron((flat == n).astype(float), np.ones((Z, Z))), sigma * Z) for n in names]
    return names[np.argmax(big, 0)]


# --- the trees; numbers per stage are 1x pixels in the cell ---
def kite(c, stage):
    cx = 17.5
    rx, ry, cy, tip = [(7.5, 4.5, 55.5, 72.7), (10., 5.5, 50.5, 72.6), (13., 7.5, 44.6, 72.6), (15.5, 8.5, 39.5, 72.4),
                       (15.5, 8.5, 40.5, 73.), (15.5, 8.5, 40.5, 73.), (15.5, 8.5, 40.5, 73.)][stage]
    stick(c, cx, 69.5 if stage < 6 else 64)
    body, _ = pointed(cx, tip, cy, rx, ry)
    top = ellipse(cx, cy, rx, ry)
    k = rx / 15.5
    away = np.abs(Y - cy) / ry
    band = .5 * min(1, k + .3) + 2. * k * np.clip(away, 0, 1)       # the ribbon over the top, narrow in the middle
    down = np.clip((tip - Y) / (tip - cy - ry), 0, 1)
    front = (np.abs(X - cx) <= .45 + 2.05 * k * down) & body & ~top & (Y > cy)
    across = np.abs(Y - cy) <= .3 + 1.2 * k * np.clip(np.abs(X - cx) / rx, 0, 1)
    c.smooth(4, lambda x, y: (x, y), (.7, 2))
    if stage < 6:
        c.put(body, 7)
        c.smooth(7, lambda x, y: ((x - cx) / np.maximum(tip - y, 1.2) * 16, y), (.6, 6))
        c.put(top, 2)
    if stage == 5:      # the left half of the front and the right half of the back have come off
        c.put(body & (X < cx) & (Y > cy - 1.3), 6)
        gone = (X > cx) & (Y < cy + 1.2 + .06 * (X - cx))
        c.mat[gone] = 0
        c.put((np.abs(X - cx) <= 2.5) & (X > cx) & top & (Y < cy) & (Y > cy - 6), 4)
    if stage == 6:
        c.put((np.abs(X - cx) <= 1.5 + .2 * np.clip(41.5 - Y, 0, 5)) & (Y > 35) & (Y < 43), 4)
    if stage < 4:
        c.put(top & across, 3)
    elif stage == 4:
        c.put(top & across & (np.abs(X - cx) < rx - .15), 5)
    c.put(top & (np.abs(X - cx) <= band), 3)
    c.put(front & (Y < tip - 2.6 + (stage == 6) * 1.5), 4)


def lolly(c, stage):
    cx = 17.5
    r, cy, wide = [(4., 61., 4.5), (5.8, 54.8, 6.5), (7.6, 52.6, 8.5)][stage] if stage < 3 else (10.5, 46.5, 11.5)
    stick(c, cx, cy)
    ball = ellipse(cx, cy, r, r)
    lip = cy - .28 * r       # the ring round the middle, seen from above
    low = lip + .57 * r * np.sqrt(np.clip(1 - ((X - cx) / wide) ** 2, 0, 1))       # its front edge
    inside = np.abs(X - cx) <= wide
    thick, under = (.7 if stage < 2 else 1.), .3 * r
    c.put(ball, 9)
    c.put((ball | inside & (Y > lip) & (Y < lip + under)) & (Y > low) & (Y < low + under), 11)
    ring = inside & (Y >= low - .1) & (Y <= low + thick) & (Y >= lip)
    c.put(ring, 10, np.where(Y < low + thick * .45, 1.07, .9))
    if stage > 3:       # bitten: outline of the 1x
        kept = spread((c.flat > 0).astype(int), .62) > 0
        if stage == 4:
            kept = ~ellipse(25.3, 37.2, 6.2, 6.2) | (Y > 43.6)
        c.mat[~kept & (Y < cy + r)] = 0


def rim_points(cx, cy, rx, ry, angles):
    a = np.radians(angles)
    return cx + rx * np.cos(a), cy + ry * np.sin(a)


def parasol(c, stage):
    cx, tip, cy, rx, ry, top = [(17.5, 64.2, 66.8, 5.5, 2.7, 64), (17.5, 58.2, 61.8, 9.5, 4., 58), (17.5, 49.2, 54., 12.5, 5.7, 49),
                                (17.5, 41.2, 49.4, 15.5, 7.5, 41), (17.5, 46.2, 54.4, 15.5, 7.5, 42), (17.5, 52.2, 60.4, 15.5, 7.5, 42),
                                (16.5, 60.2, 68.4, 14.6, 7.5, 42)][stage]
    pole(c, cx, top, 75)
    if stage < 6:
        cover, _ = pointed(cx, tip, cy, rx, ry)
        c.put(cover, 7)
    ends = list(zip(*rim_points(cx, cy, rx - .2, ry - .2, [-157.5, 157.5, 112.5, 67.5, 22.5, -22.5])))
    # The cover sags a little between tip and rim.
    lines = [([cx, (cx + ex) / 2, ex], [tip + .3, (tip + ey) / 2 - .035 * rx, ey]) for ex, ey in ends]
    strokes(c, lines, RIB, .3 if stage < 2 else .38)
    c.put(ellipse(cx, tip + .35, 1.5 if stage > 1 else 1., .75), RIB)


def tube(c, stage):
    cx, wide, narrow = 17.5, (10.5, 5.5), (6.5, 3.5)
    inner = 40.5 if stage > 4 else 41.5
    tops = {0: [(51.5, 54.5)], 1: [(53.5, 61.5), (41.5, 48.5)], 2: [(58.5, 62.5), (49.5, 53.5), (41.5, 44.5)], 3: [(41.5, 62.5)],
            4: [(45.5, 67.5)], 5: [(50.5, 71.5)], 6: []}[stage]
    drum(c, cx, inner, 70.5 if stage == 6 else 71.5, *narrow, INNER, None)
    for top, bottom in tops:
        front = (Y > top) if top != inner else np.zeros(X.shape, bool)
        keep = c.mat.copy()
        drum(c, cx, top, bottom, *wide, 15, 14)
        lid = ellipse(cx, top, *wide)
        edge = lid & ~ellipse(cx, top - .28, wide[0] - .3, wide[1] - .12) & (Y > top - 2)
        c.shade[edge] = 1.28       # the light on its front edge
        # What stands in the ring: the inner tube up to its own front line.
        stands = (np.abs(X - cx) <= narrow[0]) & ((Y < top) | ellipse(cx, top, *narrow)) & (keep == INNER)
        c.mat[stands], c.shade[stands] = INNER, 1
        dark = ellipse(cx, top, *narrow) & ~ellipse(cx, top - .3, narrow[0], narrow[1]) & front
        c.shade[dark] = .8
    above = [t for t in tops if t[0] == inner]
    # Rings higher up hide the tube behind them again.
    for top, bottom in tops[1:]:
        front = (np.abs(X - cx) <= wide[0]) & (Y > top) & (Y <= bottom) | ellipse(cx, bottom, *wide)
        c.put(front & ~ellipse(cx, top, *wide), 15)
    c.put(ellipse(cx, inner, *narrow), INNER_TOP)
    if above:
        c.shade[ellipse(cx, inner, *narrow) & ~ellipse(cx, inner + .3, *narrow) & (Y < inner)] = .86
    for name in (15, INNER):
        c.smooth(name, lambda x, y: (x, y), (.6, 6))
    c.smooth(14, lambda x, y: (x, y), (1.2, .8))


def curve(points, n=24):
    """A smooth line through points."""
    p = np.array(points, float)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    t = np.linspace(0, s[-1], n)
    return PchipInterpolator(s, p[:, 0])(t), PchipInterpolator(s, p[:, 1])(t)


def umbrella(c, stage):
    cx, top, sx, sy, tip, foot = [(16.5, 55.1, .47, .42, 53, 75), (17.5, 52.1, .665, .62, 50, 75), (17.5, 46.1, .8, .79, 44, 77)][stage] if stage < 3 \
        else (17.5, 40.1, 1, 1, 37, 75)

    def at(points, side=1):
        return curve([(cx + side * u * sx, top + v * sy) for u, v in points])
    outer = [(0, .3), (3.5, .35), (6.5, 1.3), (9, 2.6), (11.5, 4.8), (13.4, 7.6), (14.6, 10.6), (15.1, 13.6)]
    middle = [(0, .5), (3.2, 1.2), (5.4, 2.8), (7, 5), (8.2, 7.4), (9, 9.6)]
    inner = [(0, .5), (1.5, 1.3), (3, 3.2), (4.4, 5.8), (5.8, 8.8), (7, 11.8), (8.2, 15), (9.1, 18.7)]
    hem = [(15.1, 13), (13.2, 12.8), (11.4, 13.6), (10, 15.4), (9, 18)]
    arch = [(9.1, 18.4), (7, 16.7), (4, 15.8), (0, 15.5)]
    pole(c, cx, tip, foot)

    def inside(lines):
        """Pixels within a closed outline."""
        px, py = np.concatenate([a for a, _ in lines]), np.concatenate([b for _, b in lines])
        hit = np.zeros(X.shape, bool)
        for i in range(len(px)):
            ax, ay, bx, by = px[i - 1], py[i - 1], px[i], py[i]
            if ay != by:
                hit ^= ((ay > Y) != (by > Y)) & (X < (bx - ax) * (Y - ay) / (by - ay) + ax)
        return hit

    def back(line):
        return line[0][::-1], line[1][::-1]
    left, right = stage < 4, stage < 5
    for side, there in ((-1, left), (1, right)):
        if there:
            c.put(inside([at(outer, side), at(hem, side), back(at(inner, side))]), 7)
        else:
            strokes(c, [at(middle, side)], RIB, .3)
    if stage < 6:
        c.put(inside([at(inner, -1), at(arch, -1), back(at(arch, 1)), back(at(inner, 1))]), 16)
    strokes(c, [at(line, side) for line in (outer, inner) for side in (-1, 1)], RIB, .3 if stage < 2 else .38)
    pole(c, cx, tip, top + .4)


def mushroom(c, stage):
    flat = c.flat.copy()
    skin = c.pick(17, 18)
    rows = np.nonzero((flat == skin).any(1))[0]
    spots = (flat > 18) & (y1 < rows[-1] + .9) & (ndimage.binary_fill_holes(flat == skin) | (y1 < rows[-1] - 1))
    flat[spots] = skin
    c.mat = spread(flat, .75 if stage < 2 else .95)
    cap = c.mat == skin
    if stage in (3, 4):
        cap = np.where(Y < 53.2, ellipse(17.5, 53.2, 15.5, 13.2), ellipse(17.5, 53.2, 15.5, 6.6))
        c.mat[c.mat == skin] = 0
        c.mat[cap] = skin
    label, n = ndimage.label(spots)
    for i in range(1, n + 1):
        part = label == i
        name = int(c.flat[part][0])
        mx, my, m = x1[part].mean(), y1[part].mean(), part.sum()
        cov = np.cov(np.vstack([x1[part], y1[part]]), bias=True) + np.eye(2) / 12 if m > 1 else np.eye(2) / 12
        dx, dy = X - mx, Y - my
        q = np.linalg.inv(cov)
        c.put(cap & (q[0, 0] * dx * dx + 2 * q[0, 1] * dx * dy + q[1, 1] * dy * dy <= 4), name)
    for name in np.unique(c.flat[c.flat > 21]):
        c.smooth(int(name), lambda x, y: (x, y), (.9, 1.6))


GREEN, PAINT = (25, 26), (7, 6)


def cone(c, stage):
    cx, tip, cy, rx, ry = [(18., 56.8, 68., 6., 3.8), (18.5, 50.8, 67.2, 7.5, 4.7), (17.5, 40., 65.6, 11.5, 6.3)][stage] if stage < 3 else (17.5, 29.8, 63.5, 15.5, 8.4)
    column(c, cx if stage != 2 else 17., cy, 73 if stage > 2 else 72.8, [1., 1., 2.][stage] if stage < 3 else 2.5)
    mask, angle = pointed(cx, tip, cy, rx, ry)
    if stage == 6:
        mask &= (Y > 53)
    step = 24 if stage > 1 else 20
    turn = (np.degrees(angle) - 1.5) / (360 / step)
    # Stripes of a pixel's width at the base run together near the tip: there the 1x has leaves only.
    paint = (np.round(turn).astype(int) % 2 == 1) & (Y > tip + .16 * (cy - tip))
    green, blue = c.put(mask & ~paint, GREEN), c.put(mask & paint, PAINT)
    edge = np.abs(np.abs(turn - np.round(turn)) - .5) * np.maximum(Y - tip, 0) / (cy - tip) * rx * .26
    c.shade[mask & paint & (edge < .13)] = .9
    for name in (green, blue):
        c.smooth(name, lambda x, y: ((x - cx) / np.maximum(y - tip, 2.) * (cy - tip), y), (1.6, 5))
    if stage == 6:
        c.put(ellipse(cx, 53, 11.6, 5.3), 29)
        column(c, cx, 45.6, 52.4, lid=27)


def ball(c, stage):
    cx, cy, rx, r, low = [(17.5, 63.5, 4.5, 4.5, 73.2), (18.5, 58., 6.5, 6.2, 73.2), (17.5, 51.5, 9.5, 9.5, 73.), (17.5, 48.5, 12.5, 12.5, 73.),
                          (17.5, 48.5, 12.5, 12.5, 73.), (17.5, 48.5, 9.5, 12.5, 73.), (17.5, 49.6, 0, 0, 73.)][stage]
    if stage == 6:
        column(c, cx, cy, low, lid=27)
        return
    column(c, 17. if stage == 2 else cx, cy, low, [1.5, 1.5, 2., 2.5, 2.5, 2.5][stage], wood=(28, 30))
    u, v = (X - cx) / rx, (cy - Y) / r
    d = np.sqrt(np.clip(1 - u * u - v * v, 0, 1))
    height = v * .866 + d * .5
    on = u * u + v * v <= 1
    c.put(on, GREEN)
    c.put(on & ((height < .72) & (height > .53) | (height < -.024) & (height > -.33)), PAINT)


def rings(c, stage):
    cx = 17.5
    column(c, cx, 38.6, 73.8, lid=27)
    all_ = [(60., 15.5, 8.), (51.5, 12.5, 6.6), (43., 9.5, 5.2)]
    for i, (cy, rx, ry) in enumerate(all_):
        if i not in ([], [0], [0, 1], [0, 1, 2], [0, 1, 2], [1, 2], [2])[stage]:
            continue
        pole_ = c.mat == c.pick(28), c.mat == 27
        side = c.pick(*PAINT)
        drum(c, cx, cy, cy + 4, rx, ry, PAINT, 25)
        c.shade[ellipse(cx, cy, rx, ry) & ~ellipse(cx - .3, cy - .1, rx - .35, ry - .3) & (X > cx - rx * .3)] = 1.35
        c.shade[(c.mat == side) & ellipse(cx, cy + .4, rx, ry) & (Y > cy)] = .88
        stands = (np.abs(X - cx) <= 2.5) & (Y < cy) | ellipse(cx, cy, 2.5, 1.4 if stage == 1 or stage == 2 and i or i == 2 else .5)
        c.mat[pole_[0] & stands], c.shade[pole_[0] & stands] = c.pick(28), 1
        c.mat[pole_[1]], c.shade[pole_[1]] = 27, 1
    c.smooth(c.pick(*PAINT), lambda x, y: (x, y), (.8, 1.2))


BUILDERS = [kite, lolly, parasol, tube, umbrella, mushroom, cone, ball, rings]


# --- colours from the 1x ---
def cut(a, col, row):
    return a[1 + 81 * row:81 + 81 * row, 1 + 36 * col:36 + 36 * col]


def mean(cell, name, train, values, where):
    """For the 4x pixels `where`: the mean of `values` over the 1x pixels `train` around them, in the space of the material."""
    coords, sigma_ = cell.space.get(name, (lambda x, y: (x, y), (.75, .75)))
    a, b = coords(x1[train], y1[train])
    p, q = coords(X[where], Y[where])
    out = np.zeros((where.sum(),) + values.shape[2:])
    known = values[train].astype(float)
    for i in range(0, len(p), 4000):
        d = ((p[i:i + 4000, None] - a) / sigma_[0]) ** 2 + ((q[i:i + 4000, None] - b) / sigma_[1]) ** 2
        w = np.exp(-.5 * (d - d.min(1, keepdims=True)))
        out[i:i + 4000] = (w @ known) / (w.sum(1, keepdims=True) if known.ndim > 1 else w.sum(1))
    return out


def colour(cell, small, plain, rng):
    """The 4x sprite in the colours of a 1x one. `plain` is the same sprite without snow."""
    out = np.zeros(cell.mat.shape + (3,)) + BLUE
    snowy = (small != plain).any(2) if plain is not None else np.zeros((H, W), bool)
    noise = rng.standard_normal(cell.mat.shape)
    lumps = ndimage.gaussian_filter(noise, 1.6)
    frost = ndimage.gaussian_filter(noise, .7)      # on candy the snow is fine frost instead of patches
    lumps, frost = lumps / lumps.std() * .14, frost / frost.std() * .3
    for name in np.unique(cell.mat[cell.mat > 0]):
        name, where = int(name), cell.mat == name
        train = cell.flat == name
        if not train.any():     # too small to show at 1x
            near = {RIB: POLE, 27: 28}.get(name)
            train = cell.flat == near if near is not None and (cell.flat == near).any() else cell.flat > 0
        share = mean(cell, None, train, snowy.astype(float), where) if snowy.any() else np.zeros(where.sum())
        full = share > .5 + (frost if name in CANDY else lumps)[where] if 0 < snowy[train].mean() < .97 else np.full(share.shape, snowy[train].mean() >= .97)
        for snow in (False, True):
            part = where.copy()
            part[where] = full == snow
            source = train & (snowy == snow)
            if not part.any():
                continue
            if not source.any():
                source = train
            rgb = mean(cell, None if snow else name, source, small, part)
            shade = cell.shade[part]
            if snow:
                shade = 1 + (shade - 1) * .4
            if name in GRAINY:
                rough = 5 if not snow and name not in (19, 20, 21, 22, 23) else 3
                shade = shade * (1 + rough / 100 * rng.integers(-1, 2, part.sum()))
            out[part] = np.clip(rgb * shade[:, None], 0, 255)
    return out.round().astype(np.uint8)


def draw(row, stage, flat):
    cell = Cell(cut(flat, stage, row).astype(int))
    cell.flat = np.where(cell.flat == flat[2, 2], 0, cell.flat)
    BUILDERS[row](cell, stage)
    return cell


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--board")
    args.add_argument("rows", nargs="*", type=int)
    args = args.parse_args()
    mask = Image.open(TREES / "64/toyland_trees_palmask.png")
    flat = np.asarray(mask).astype(int)
    small = {n: np.asarray(Image.open(TREES / f"64/{n}_32bpp.png").convert("RGB")) for n in SHEETS}
    rows = args.rows or range(9)
    big = {n: np.full((730 * Z, 253 * Z, 3), 255, np.uint8) for n in SHEETS}
    index = np.full((730 * Z, 253 * Z), flat[0, 0], np.uint8)
    for row in rows:
        for stage in range(7):
            cell = draw(row, stage, flat)
            a, b = np.array([1 + 81 * row, 1 + 36 * stage]) * Z
            box = slice(a, a + H * Z), slice(b, b + W * Z)
            index[box] = np.where(cell.mat > 0, cell.mat, flat[2, 2])
            for n in SHEETS:
                plain = cut(small[n.replace("_snow", "")], stage, row) if "_snow" in n else None
                big[n][box] = colour(cell, cut(small[n], stage, row), plain, np.random.default_rng(row * 7 + stage))
            on = np.kron(cell.flat > 0, np.ones((Z, Z))) > 0
            if args.board:
                print(BUILDERS[row].__name__, stage, "overlap %.3f" % ((on & (cell.mat > 0)).sum() / (on | (cell.mat > 0)).sum()))
    if args.board:
        strips = []
        for row in rows:
            for n in ("toyland_trees", "toyland_trees_nocc", "toyland_trees_nocc_snow"):
                top = 1 + 81 * row + 22
                strips.append(np.kron(small[n][top:82 + 81 * row], np.ones((Z, Z, 1), np.uint8)))
                strips.append(big[n][top * Z:(82 + 81 * row) * Z])
        Image.fromarray(np.vstack(strips)).save(args.board)
        return
    for n in SHEETS:
        Image.fromarray(big[n]).save(TREES / f"256/{n}_32bpp.png")
    out = Image.fromarray(index, "P")
    out.putpalette(mask.getpalette())
    out.save(TREES / "256/toyland_trees_palmask.png")


if __name__ == "__main__":
    main()
