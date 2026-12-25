#!/usr/bin/env python3
"""Small sprite painter: simple 3D shapes in, 4x pixel art in the OpenTTD palette out.

Units are 1x pixels of the side view: x runs forward from the tail, y to the vehicle's right (0 is the
centre line), z up from the road. Vehicles in OpenGFX2 are not drawn in one true projection, so every one
of the 8 views has its own affine projection (view_matrix), fitted to the 1x silhouettes.

A model is a list of Part(sdf, paint). paint(p, n, view) returns (ramp, value): the ramp picks a palette
range, the value is a position on it before light, ambient shade, edges and surface noise are added.
Values are averaged over 4x4 samples per pixel and only then rounded to a palette entry, so there is no
blending outside the palette and no soft outline.
"""
from dataclasses import dataclass
from typing import Callable
import numpy as np

# Left, width and height of the 8 views in a 1x sheet cell (template_vehicle_road_8view).
CELLS = [(1, 8, 23), (10, 22, 19), (33, 31, 15), (65, 22, 19), (88, 8, 23), (97, 22, 19), (120, 31, 15), (152, 22, 19)]
CELL_W, CELL_H = 174, 24
BACKGROUND = (0, 0, 255)

RAMPS = {
    # Company colour: palette 198-205. Must stay exact.
    "cc": [(8, 24, 88), (12, 36, 104), (20, 52, 124), (28, 68, 140), (40, 92, 164), (56, 120, 188), (72, 152, 216), (100, 172, 224)],
    "grey": [(v, v, v) for v in (16, 32, 48, 64, 80, 100, 116, 132, 148, 168, 184, 200, 216, 232, 252)],
    "glass": [(36, 40, 68), (48, 52, 84), (64, 64, 100), (80, 80, 116), (100, 100, 136), (132, 132, 164), (172, 172, 192), (212, 212, 224)],
    "red": [(68, 0, 0), (92, 0, 0), (128, 0, 0), (160, 0, 0), (196, 0, 0), (224, 0, 0)],
    "yellow": [(156, 96, 16), (184, 120, 24), (212, 156, 32), (232, 184, 16), (252, 212, 0), (252, 248, 128)],
}
RAMP_IDS = list(RAMPS)

# Screen heading of "forward" and "right" as (east, south).
_D = 2 ** -0.5
HEADING = [((0, -1), (1, 0)), ((_D, -_D), (_D, _D)), ((1, 0), (0, 1)), ((_D, _D), (-_D, _D)),
           ((0, 1), (-1, 0)), ((-_D, _D), (-_D, -_D)), ((-1, 0), (0, -1)), ((-_D, -_D), (_D, -_D))]


def view_matrix(view, length=28, **o):
    """Projection of a view: screen = M @ (x, y, z, 1), in 1x pixels of the cell."""
    m = {
        0: [[0, 1, 0, 4], [-.42, 0, -1, 23]],
        1: [[.50, .86, 0, 4.42], [-.255, .415, -.78, 18.45]],
        2: [[1, 0, 0, 2], [0, .54, -1, 13.3]],
        3: [[.50, -.83, 0, 4.24], [.258, .425, -.78, 11.6]],
        4: [[0, -1, 0, 4], [.48, 0, -.93, 23 - .48 * length]],
    }
    if view in m:
        a = np.array(m[view], float)
    else:  # mirror image of 3, 2, 1
        a = np.array(m[8 - view], float)
        w = CELLS[view][1]
        a[0] *= -1
        a[0, 3] += w
        a[:, 1] *= -1
    for k, (r, c) in {"kx": (0, 0), "ky": (1, 0), "wx": (0, 1), "wy": (1, 1), "kz": (1, 2), "ox": (0, 3), "oy": (1, 3)}.items():
        a[r, c] += o.get(k, 0)
    return a


@dataclass
class Part:
    sdf: Callable
    paint: Callable
    noise: float = 1.0
    follow: float = 1.0  # share of the 1x guide that applies to this part


# --- shapes: functions of an (n, 3) array, negative inside ---
def box(x0, x1, y0, y1, z0, z1, r=0.0):
    c = np.array([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2])
    h = np.array([(x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2]) - r

    def f(p):
        q = np.abs(p - c) - h
        return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r
    return f


def cyl(axis, centre, radius, half, r=0.0):
    c = np.array(centre, float)
    others = [i for i in range(3) if i != axis]

    def f(p):
        q = p - c
        a = np.hypot(q[:, others[0]], q[:, others[1]]) - radius + r
        b = np.abs(q[:, axis]) - half + r
        return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r
    return f


def ellipsoid(centre, radii):
    c, s = np.array(centre, float), np.array(radii, float)

    def f(p):
        q = (p - c) / s
        k = np.linalg.norm(q, axis=1)
        return (k - 1) * s.min()
    return f


def prism(axis, poly, lo, hi, r=0.0):
    """Polygon in the two other axes, extruded along axis from lo to hi, with rounded edges."""
    pts = np.array(poly, float)
    o = [i for i in range(3) if i != axis]
    mid, half = (lo + hi) / 2, (hi - lo) / 2

    def f(p):
        q = p[:, o]
        d = np.full(len(p), 1e9)
        s = np.ones(len(p))
        for i in range(len(pts)):
            a, b = pts[i], pts[i - 1]
            e, w = b - a, q - a
            t = np.clip((w @ e) / (e @ e), 0, 1)[:, None]
            d = np.minimum(d, ((w - e * t) ** 2).sum(1))
            c1, c2, c3 = q[:, 1] >= a[1], q[:, 1] < b[1], e[0] * w[:, 1] > e[1] * w[:, 0]
            s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
        d2 = s * np.sqrt(d) + r
        dz = np.abs(p[:, axis] - mid) - half + r
        return np.hypot(np.maximum(d2, 0), np.maximum(dz, 0)) + np.minimum(np.maximum(d2, dz), 0) - r
    return f


def intersect(*fs):
    return lambda p: np.max([f(p) for f in fs], axis=0)


def cut(a, *bs):
    return lambda p: np.max([a(p)] + [-b(p) for b in bs], axis=0)


def union(*fs):
    return lambda p: np.min([f(p) for f in fs], axis=0)


def smooth_union(k, a, b):
    def f(p):
        x, y = a(p), b(p)
        h = np.maximum(k - np.abs(x - y), 0) / k
        return np.minimum(x, y) - h * h * k / 4
    return f


def mirror_y(f):
    return lambda p: f(np.column_stack([p[:, 0], np.abs(p[:, 1]), p[:, 2]]))


def solid(ramp, value):
    i = RAMP_IDS.index(ramp)
    return lambda p, n, view: (np.full(len(p), i), np.full(len(p), float(value)))


def value_noise(p, scale, seed):
    """Smooth 3D noise in about -1..1."""
    q = p / np.array(scale) + 1000
    i = np.floor(q).astype(np.int64)
    f = q - i
    f = f * f * (3 - 2 * f)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = (i[:, 0] + dx) * 73856093 ^ (i[:, 1] + dy) * 19349663 ^ (i[:, 2] + dz) * 83492791 ^ seed * 2654435761
                h = (h ^ (h >> 13)) * 1274126177 & 0xffffffff
                h = ((h ^ (h >> 16)) & 0xffff) / 32767.5 - 1
                w = np.where(dx, f[:, 0], 1 - f[:, 0]) * np.where(dy, f[:, 1], 1 - f[:, 1]) * np.where(dz, f[:, 2], 1 - f[:, 2])
                out = out + h * w
    return out


# How much light moves the value on each ramp (east, up, south).
LIGHT = {"cc": (1.35, 1.35, 0.1), "grey": (2.6, 3.6, 0.3), "glass": (1.3, 0.6, 0), "red": (.5, .5, 0), "yellow": (.4, .4, 0)}


def ramp_values(rgb):
    """Nearest ramp and position on it for every pixel of an RGB array."""
    a = np.asarray(rgb).astype(int)
    best = np.full(a.shape[:2], 1 << 30)
    ramp, value = np.full(a.shape[:2], -1), np.zeros(a.shape[:2])
    for k, name in enumerate(RAMP_IDS):
        for i, c in enumerate(RAMPS[name]):
            d = ((a - c) ** 2).sum(2)
            ramp, value, best = np.where(d < best, k, ramp), np.where(d < best, i, value), np.minimum(d, best)
    empty = (a == [0, 0, 255]).all(2) | (a == [255, 255, 255]).all(2)
    ramp[empty] = -1
    return ramp, value


def blur(a, sigma):
    r = int(sigma * 3) + 1
    k = np.exp(-np.arange(-r, r + 1) ** 2 / (2 * sigma ** 2))
    for axis in (0, 1):
        a = np.apply_along_axis(np.convolve, axis, np.pad(a, [(r, r) if i == axis else (0, 0) for i in (0, 1)]), k, "valid")
    return a


def guide_shift(guide, ramp4, v4, mask4, zoom):
    """How far each 4x value is from the 1x shading, compared per ramp and smoothed."""
    ramp1, v1 = ramp_values(guide)
    shift = np.zeros_like(v4)
    for k in range(len(RAMP_IDS)):
        same = mask4 & (ramp4 == k) & (np.kron(ramp1, np.ones((zoom, zoom))) == k)
        if not same.any():
            continue
        diff = np.where(same, np.kron(v1, np.ones((zoom, zoom))) - v4, 0)
        s = zoom * .55
        near, far = blur(same.astype(float), s), blur(same.astype(float), s * 4)
        d = (blur(diff, s) + .05 * blur(diff, s * 4) / 16) / (near + .05 * far / 16 + 1e-6)
        shift = np.where(mask4 & (ramp4 == k), d, shift)
    return np.clip(shift, -4, 5)


def stroke_field(h, w, axis, seed):
    """Short pixel strokes along a direction on screen, -1..1, constant within a stroke."""
    y, x = np.mgrid[0:h, 0:w]
    dx, dy = axis
    if abs(dx) < abs(dy):  # upright strokes
        x, y, dx, dy = y, x, dy, dx
    slope = dy / dx
    slope = np.sign(slope) * .5 if abs(slope) > .2 else 0  # the 2:1 pixel lines
    row = np.floor(y - slope * x + .25).astype(np.int64) + 500

    def hashed(a, b):
        k = (a * 73856093 ^ b * 19349663 ^ (seed + 3) * 83492791) & 0xffffffff
        k = ((k ^ (k >> 13)) * 1274126177) & 0xffffffff
        return ((k ^ (k >> 16)) & 0xffff) / 65535
    length = 4 + np.floor(hashed(row, 0 * row) * 5)
    run = np.floor((x + hashed(row, 0 * row + 1) * 9) / length).astype(np.int64)
    return hashed(row, run + 7) * 2 - 1


def render(parts, view, zoom=4, ss=4, seed=1, matrix=None, strokes=0.6, outline=0.9, edge=0.7, ao=1.0,
           guide=None, follow=0.7, lift=0.0, long_roof=False):
    """Returns (rgb uint8 image, mask) at zoom times the 1x cell size.

    guide is the 1x sprite (RGB array of the cell). The light and shade of each 1x pixel then pulls the 4x
    pixels it covers towards it, by the share follow. Shapes and fine detail stay those of the model.
    lift makes company colour lighter by that many steps. long_roof lays the strokes of a roof along the vehicle.

    There is no random grain. Upstream's surfaces are flat bands of colour broken up by short strokes that
    follow the panel, with clean one pixel lines along creases. So paint returns lines apart from shade.
    """
    _, w1, h1 = CELLS[view]
    w, h = w1 * zoom, h1 * zoom
    m = view_matrix(view) if matrix is None else matrix
    a = m[:, :3]
    # Ray: the null direction of the projection, pointing down into the scene.
    d = np.cross(a[0], a[1])
    d /= np.linalg.norm(d)
    if d[2] > 0 or (abs(d[2]) < 1e-9 and d[1] > 0):
        d = -d
    ys, xs = np.mgrid[0:h * ss, 0:w * ss]
    s = np.column_stack([(xs.ravel() + .5) / (ss * zoom), (ys.ravel() + .5) / (ss * zoom)]) - m[:, 3]
    p = s @ np.linalg.pinv(a).T
    centre = np.array([14, 0, 5.0])
    p += d * (((centre - p) @ d) - 32)[:, None]
    n_rays = len(p)
    t = np.zeros(n_rays)
    alive = np.arange(n_rays)
    hit = np.zeros(n_rays, bool)

    def field(q):
        return np.min([part.sdf(q) for part in parts], axis=0)

    for _ in range(110):
        q = p[alive] + d * t[alive, None]
        dist = field(q)
        done = dist < 0.012
        hit[alive[done]] = True
        t[alive] += np.where(done, 0, np.maximum(dist * .9, .008))
        alive = alive[~done & (t[alive] < 64)]
        if not len(alive):
            break
    idx = np.where(hit)[0]
    q = p[idx] + d * t[idx, None]
    e = 0.05
    grad = np.column_stack([field(q + np.eye(3)[k] * e) - field(q - np.eye(3)[k] * e) for k in range(3)])
    n = grad / np.maximum(np.linalg.norm(grad, axis=1), 1e-9)[:, None]
    owner = np.argmin([part.sdf(q) for part in parts], axis=0)
    ramp = np.zeros(len(q), int)
    val = np.zeros(len(q))
    grain = np.zeros(len(q))
    keep = np.zeros(len(q))
    line = np.zeros(len(q))
    ink = np.full((len(q), 2), -1.0)
    for k, part in enumerate(parts):
        sel = owner == k
        if sel.any():
            r, v, *drawn = part.paint(q[sel], n[sel], view)
            if drawn:
                line[sel], ink[sel] = drawn
            ramp[sel], val[sel], grain[sel], keep[sel] = r, v, part.noise, part.follow
    # Light comes from the right of the screen and from above, whatever way the vehicle faces.
    (fe, fs), (re, rs) = HEADING[view]
    east, south, up = n[:, 0] * fe + n[:, 1] * re, n[:, 0] * fs + n[:, 1] * rs, n[:, 2]
    gain = np.array([LIGHT[r] for r in RAMP_IDS])[ramp]
    val += gain[:, 0] * east + gain[:, 1] * np.clip(up, -.7, 1) + gain[:, 2] * south
    wide = np.array([len(RAMPS[r]) for r in RAMP_IDS])[ramp] / 8
    # Ambient shade in corners and under overhangs, lighter lines along edges.
    occ = sum(np.clip(1 - field(q + n * r) / r, 0, 1.5) * k for r, k in ((.35, .8), (1.1, 1.1), (2.6, 1.3)))
    val -= ao * occ * wide
    ridge = np.clip(1 + field(q - n * .4) / .4, 0, 1)
    val += edge * ridge * wide * np.clip(.25 + up + .6 * east, -.4, 1)

    # Reduce: majority ramp, then the mean value of that ramp's samples.
    pix = (idx // (w * ss) // ss) * w + (idx % (w * ss)) // ss
    count = np.zeros((w * h, len(RAMP_IDS)))
    total = np.zeros((w * h, len(RAMP_IDS)))
    np.add.at(count, (pix, ramp), 1)
    np.add.at(total, (pix, ramp), val)
    mask = (count.sum(1) >= ss * ss / 2)
    best = count.argmax(1)
    v = total[np.arange(w * h), best] / np.maximum(count[np.arange(w * h), best], 1)
    samples = np.maximum(count.sum(1), 1)
    rough = np.bincount(pix, grain, w * h) / samples
    mask2 = mask.reshape(h, w)
    if guide is not None:
        v = v + follow * np.bincount(pix, keep, w * h) / samples * guide_shift(guide, best.reshape(h, w), v.reshape(h, w), mask2, zoom).ravel()
    pad = np.pad(mask2, 1)
    # Outline: darker where the sprite ends to the left, right or below.
    border = (~pad[1:-1, :-2] * .7 + ~pad[1:-1, 2:] * .5 + ~pad[2:, 1:-1] * 1.0).clip(0, 1).ravel()
    v -= outline * border * np.clip(rough * 2, .3, 1) * np.array([len(RAMPS[r]) for r in RAMP_IDS])[best] / 8
    size = np.array([len(RAMPS[r]) for r in RAMP_IDS])[best] / 8
    v += lift * (best == RAMP_IDS.index("cc"))
    # Along the vehicle on its sides, across it on roof, front and back.
    flank = np.bincount(pix, np.abs(n[:, 1]) > .6, w * h) / samples > .5
    if long_roof:
        roof = np.bincount(pix, n[:, 2] > .6, w * h) / samples > .5
        flank, size = flank | roof, np.where(roof, .4, np.where(flank, 1, .6)) * size
    calm = np.where(best == RAMP_IDS.index("glass"), 0, np.where(~flank & (view in (2, 6)), .6, 1))
    v += strokes * calm * rough * size * np.where(flank, stroke_field(h, w, a[:, 0], seed).ravel(), stroke_field(h, w, a[:, 1], seed + 50).ravel())
    v = np.rint(v)
    # Lines: a pixel belongs to one if enough of it is covered, and then takes it at full strength.
    drawn = np.bincount(pix, line != 0, w * h) / samples
    strength = np.bincount(pix, line, w * h) / np.maximum(np.bincount(pix, line != 0, w * h), 1)
    v += np.where(drawn >= .45, np.rint(strength), 0)
    inked = ink[:, 0] >= 0
    share = np.bincount(pix[inked], minlength=w * h) / samples
    if inked.any():
        votes = np.zeros((w * h, len(RAMP_IDS)))
        level = np.zeros((w * h, len(RAMP_IDS)))
        kind = ink[inked, 0].astype(int)
        np.add.at(votes, (pix[inked], kind), 1)
        np.add.at(level, (pix[inked], kind), ink[inked, 1])
        top = votes.argmax(1)
        on = share >= .4
        best = np.where(on, top, best)
        v = np.where(on, np.rint(level[np.arange(w * h), top] / np.maximum(votes[np.arange(w * h), top], 1)), v)
    # Glass: broken diagonal lines of reflected light, stronger where the pane is light.
    gy, gx = np.mgrid[0:h, 0:w]
    spark = ((gx - gy) % 7 == 0) & (gx % 4 < 2)
    pane = (best == RAMP_IDS.index("glass")) & (share < .4)
    v += np.where(pane & spark.ravel(), np.where(v >= 5, 2, 1), 0)
    rgb = np.zeros((h * w, 3), np.uint8)
    rgb[:] = BACKGROUND
    for k, name in enumerate(RAMP_IDS):
        sel = mask & (best == k)
        table = np.array(RAMPS[name], np.uint8)
        rgb[sel] = table[np.clip(np.rint(v[sel]), 0, len(table) - 1).astype(int)]
    rgb[(rgb == RAMPS["red"][0]).all(1)] = (64, 20, 8)  # the darkest red is not in the palette
    return rgb.reshape(h, w, 3), mask2
