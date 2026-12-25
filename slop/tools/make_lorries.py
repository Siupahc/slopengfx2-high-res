#!/usr/bin/env python3
"""Second and third generation lorries at 4x: upstream's own 4x bodies, new cabs, no rounded mudguards.

Usage: python slop/tools/make_lorries.py [second] [third] [--fit]
Writes graphics/vehicles/256/road_lorries_{second,third}generation{,_arctic,_tropical}_32bpp.png. Cells that upstream
leaves empty stay empty and must not get an alternative_sprites line.

At 1x the bodies are the same in all three generations, except for the rounded mudguards of the first one.
So each sprite is upstream's first generation 4x one, with the cab and the mudguards taken out and replaced.
--fit prints cab projections fitted to the 1x silhouettes, to paste into CAB_FIT.
"""
import sys
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "slop/tools"), str(ROOT / "slop/models")]
from spritekit import CELLS, RAMPS, RAMP_IDS, blur, ramp_values, render, stroke_field, view_matrix  # noqa: E402
import road_lorries as lorries  # noqa: E402

V = ROOT / "graphics/vehicles"
CLIMATES = ("", "_arctic", "_tropical")
# (climate, column block, row): block 0 is empty, 1 and 2 are loaded.
SPRITES = ([("", 0, r) for r in range(14)] + [("", 1, r) for r in (0, 6, 7, 8, 9, 12, 13)] + [("", 2, 8), ("", 2, 9)]
           + [("_arctic", *k) for k in ((0, 0), (0, 4), (0, 8), (1, 0), (2, 8))]
           + [("_tropical", *k) for k in ((0, 2), (0, 4), (0, 5), (0, 6), (0, 7), (0, 9), (1, 6), (1, 7), (2, 9))])
FLATBEDS = [("", 0, 7), ("", 0, 8)]  # the whole back wall of the cab shows on these
TANDEM = (0, 6, 8, 9)  # rows with two rear axles
# Bodies with vertical ribs; the side of the others is made of horizontal layers.
RIBBED = (4, 9, 12)
AWAY = (0, 1, 7)  # views where the body hides part of the cab

CABS = {"second": lorries.cab_second, "third": getattr(lorries, "cab_third", None)}
# Steps lighter, so that the cab is on average as light as at 1x.
LIFT = {"second": {0: .4, 1: .4, 2: .25, 3: .45, 4: .2, 5: .8, 6: .25, 7: .25}, "third": {0: .2, 1: .3, 2: .4, 3: .15, 4: .35, 5: .4, 6: .4}}
CAB_FIT = {"second": {  # started from --fit, then set by hand: keep the slopes near the 2:1 lines of the body
    0: {"oy": -1.1, "ky": .08},  # flatter, so that a strip of the back wall shows
    1: {"kz": -.12, "kx": .06, "ox": -1.66, "ky": -.03, "oy": .75, "wx": -.04},
    2: {"ox": -.3, "wy": -.08},
    3: {"kz": -.15, "kx": .05, "ox": -1.35, "ky": .025, "oy": -.6},
    4: {"oy": .8}}}
CAB_FIT["third"] = {
    0: {"oy": .745},
    1: {"kz": -.113, "oy": .712, "ox": -3.159, "kx": .111},
    2: {"kz": .05, "oy": .25, "ox": -1.952, "kx": .068, "wy": -.024},
    3: {"kz": -.138, "ky": .058, "oy": -1.405},
    4: {"oy": .539, "ky": .019}}
for _f in CAB_FIT.values():
    _f.update({5: _f[3], 6: _f[2], 7: _f[1]})
# Upstream's front wheel is reused: centre and radii in the older sheet, and how far it moves (1x pixels).
FRONT_WHEEL = {1: (18.85, 12.1, 1.75, 2.15, 0), 2: (26.4, 13.4, 1.85, 1.8, -1), 3: (12.6, 17.0, 1.55, 2.05, 0)}
# Columns of the flat blue mudguard panel of the coal lorry in the 1x sprites.
PANEL = {1: (9, 12), 2: (6, 11), 3: (3, 6), 5: (16, 19), 6: (20, 25), 7: (10, 13)}
CC, GREY, GLASS = (RAMP_IDS.index(k) for k in ("cc", "grey", "glass"))


@lru_cache(None)
def sheet(zoom, generation, climate=""):
    return np.asarray(Image.open(V / f"{zoom}/road_lorries_{generation}generation{climate}_32bpp.png").convert("RGB")).astype(int)


def cell(zoom, generation, sprite, view):
    climate, block, row = sprite
    z = zoom // 64
    x, w, h = CELLS[view]
    x, y = x + block * 174, 1 + row * 24
    return sheet(zoom, generation, climate)[y * z:(y + h) * z, x * z:(x + w) * z]


def filled(a):
    return ~(a == [0, 0, 255]).all(2)


def grid(view, z=4):
    _, w, h = CELLS[view]
    y, x = (np.mgrid[0:h * z, 0:w * z] + .5) / z
    return x, y


def grow(seed, allowed):
    while True:
        p = np.pad(seed, 1)
        n = (p[1:-1, :-2] | p[1:-1, 2:] | p[:-2, 1:-1] | p[2:, 1:-1] | seed) & allowed | seed
        if (n == seed).all():
            return seed
        seed = n


def drop_small(mask, least):
    out, left = np.zeros_like(mask), mask.copy()
    while left.any():
        seed = np.zeros_like(left)
        seed[tuple(np.argwhere(left)[0])] = True
        part = grow(seed, left)
        if part.sum() >= least:
            out |= part
        left &= ~part
    return out


def majority(cells):
    """The most common colour per pixel, and how common it is."""
    code = np.stack(cells) @ [65536, 256, 1]
    best, votes = np.zeros(code.shape[1:], int), np.zeros(code.shape[1:], int)
    for c in np.unique(code):
        n = (code == c).sum(0)
        best, votes = np.where(n > votes, c, best), np.maximum(votes, n)
    return np.stack([best >> 16, best >> 8 & 255, best & 255], 2), votes / len(cells)


@lru_cache(None)
def shared_cab(zoom, generation, view):
    """The cab that all rows of the sheets share, with its hidden parts where some row shows them."""
    x, y = grid(view, zoom // 64)
    zone = [y < 11, (x >= 16) | (y < 9) & (x >= 11) | (x >= 10.5) & (y < 13), x >= 23 if generation == "first" else x >= 21, x >= 10.5, y >= 11.5,
            x < 11.5, x < 8 if generation == "first" else x < 10, (x < 6) | (y < 9) & (x < 11) | (x < 11.5) & (y < 13)][view]
    if view in AWAY:
        a, b = (cell(zoom, generation, s, view) for s in FLATBEDS)
        return np.where(zone[..., None], a, -1), (a == b).all(2) & filled(a) & zone
    canon, votes = majority([cell(zoom, generation, s, view) for s in SPRITES])
    return canon, (votes >= .6) & filled(canon) & zone


def cab_mask(zoom, generation, sprite, view):
    canon, mask = shared_cab(zoom, generation, view)
    a = cell(zoom, generation, sprite, view)
    same = (a == canon).all(2) & mask
    if view in AWAY:  # stakes and boxes are partly equal by chance
        ramp, _ = ramp_values(a)
        x, _ = grid(view, zoom // 64)
        front = (x >= 16) if view == 1 else (x < 6) if view == 7 else np.zeros_like(same)
        same &= (ramp == CC) | (ramp == GLASS) | front
        if zoom == 256:
            same = drop_small(same, 12 if sprite[2] in (7, 8) else 60) | drop_small(same, 12) & front
            # Scraps of the cab that the comparison missed: small and surrounded by it.
            scraps = filled(a) & ~same & ((ramp == CC) | (ramp == GLASS) | (ramp == GREY))
            if sprite[2] == 8 and view and not sprite[0]:  # a back window of the older cab, hidden by a stake in row 7
                x, y = grid(view)
                same |= (np.abs(x - (16.05 if view == 1 else 5.95)) < .9) & (np.abs(y - 9.7) < 1.3) & filled(a) & (ramp != GREY)
                scraps &= ~same
            big = drop_small(scraps, 40)
            left = scraps & ~big
            while left.any():
                seed = np.zeros_like(left)
                seed[tuple(np.argwhere(left)[0])] = True
                part = grow(seed, left)
                left &= ~part
                rim = widen(part, 1) & ~part
                if (rim & same).sum() + .5 * (rim & ~filled(a)).sum() > .55 * rim.sum() and (rim & same).any():
                    same |= part
            if sprite[1] and view:  # in front of the body, a load adds nothing: the rest is an older cab redrawn there
                x, _ = grid(view)
                empty = (sprite[0], 0, sprite[2])
                body = filled(cell(zoom, generation, empty, view)) & ~cab_mask(zoom, generation, empty, view)
                same |= ((x > 16.6) if view == 1 else (x < 5.4)) & filled(a) & ~body
    return same


@lru_cache(None)
def shared_mudguard(view, tandem):
    """Blue pixels that all rows with the same axles share, next to the rear wheels."""
    rows = [s for s in SPRITES if (s[2] in TANDEM) == tandem]
    first, votes = majority([cell(256, "first", s, view) for s in rows])
    ramp, _ = ramp_values(first)
    x, y = grid(view)
    cx, cy = rear_wheels(view, tandem)
    near = (np.abs(x - cx) < (5.2 if tandem else 3.6)) & (np.abs(y - cy) < 5)
    blue = near & filled(first) & (ramp == CC)
    main = drop_small(blue & (votes >= .65), 30)
    for _ in range(4):  # its thin end only touches it by the corners
        main |= widen(main, 1) & blue & (votes >= .65)
    return first, main


def rear_wheels(view, tandem):
    centre = {(1, 0): (9.9, 14), (1, 1): (8.6, 14), (2, 0): (8.6, 12.5), (2, 1): (9.6, 12.5), (3, 0): (5.2, 14), (3, 1): (6.2, 13)}
    cx, cy = centre[min(view, 8 - view), int(tandem)]
    if view > 4:
        cx = CELLS[view][1] - cx
    return cx, cy


def smooth_guide(one, ramp_name, z=4):
    """Shade of one ramp in a 1x cell, interpolated to 4x; other pixels count as missing."""
    ramp, value = ramp_values(one)
    ok = np.kron(ramp == RAMP_IDS.index(ramp_name), np.ones((z, z))).astype(float)
    v = np.kron(value, np.ones((z, z))) * ok
    s = z * .5
    return (blur(v, s) + 1e-3 * blur(v, 4 * s)) / (blur(ok, s) + 1e-3 * blur(ok, 4 * s) + 1e-9)


def coal_mudguards(img, blue, new1, view):
    """Coal lorry: one flat blue panel, the rest is bare metal."""
    h, w = blue.shape
    x = np.mgrid[0:h, 0:w][1] / 4
    lo, hi = PANEL[view]
    panel = blue & (x >= lo) & (x < hi)
    strokes = .7 * stroke_field(h, w, view_matrix(view)[:, 0], 5)
    around = np.pad(panel, 1)
    edge = panel & ~(around[1:-1, :-2] & around[1:-1, 2:])
    for where, name, top in ((panel, "cc", 7), (blue & ~panel, "grey", 6)):
        v = smooth_guide(new1, name) + strokes - (edge * .9 if name == "cc" else 0)
        table = np.array(RAMPS[name])
        img[where] = table[np.clip(np.rint(v), 0, top).astype(int)][where]


def shifted(a, dx, dy, fill):
    out = np.full_like(a, fill)
    h, w = a.shape[:2]
    out[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)] = a[max(0, dy):h - max(0, -dy), max(0, dx):w - max(0, -dx)]
    return out


def widen(mask, n):
    p = np.pad(mask, n)
    out = np.zeros_like(p)
    for dy in range(-n, n + 1):
        for dx in range(-n, n + 1):
            out |= np.roll(p, (dy, dx), (0, 1))
    return out[n:-n, n:-n]


def foreign(a, sprite):
    """Parts that stand in front of the side of a body and must not be copied: doors, bars, stakes, struts."""
    ramp, value = ramp_values(a)
    neutral = (a.max(2) == a.min(2))
    row = sprite[2]
    if row in (1, 10):
        return neutral | (ramp == GLASS)
    if row in (7, 8):  # bluish metal
        return (a[..., 2] >= a[..., 0]) & (ramp != CC)
    if row == 13:
        return ramp == CC
    if row == 5:
        return (ramp == CC) & (value >= 5)
    return np.zeros_like(neutral)


def fill_from_side(img, hole, usable, view, new1, row):
    """Continue the side of the body where the mudguard was: copy it from further along, where it fits best."""
    ribbed = row in RIBBED
    slope = {1: -.5, 2: 0, 3: .5, 5: -.5, 6: 0, 7: .5}[view]
    ring = widen(hole, 3) & ~hole & usable
    code = img @ [65536, 256, 1]
    # No doors, stakes or shadows that are not already next to the hole at the same height.
    level = np.rint(np.mgrid[0:img.shape[0], 0:img.shape[1]][0] - slope * np.mgrid[0:img.shape[0], 0:img.shape[1]][1]).astype(int)
    allowed, near = np.zeros_like(usable), widen(hole, 3 if ribbed else 7) & ~hole & usable
    for n in np.unique(level[hole]):
        allowed |= (level == n) & np.isin(code, code[near & (np.abs(level - n) <= 1)])
    usable = usable & allowed
    want = np.kron(new1, np.ones((4, 4, 1)))
    left = hole.copy()
    options = []
    for dx in range(-48, 49, 2 if slope else 1):
        dy = int(dx * slope)
        if abs(dx) < 3:
            continue
        src, ok = shifted(img, dx, dy, 0), shifted(usable & ~hole, dx, dy, False)
        r = ring & ok
        if not (hole & ok).any() or r.sum() < .3 * ring.sum():
            continue
        seam = np.abs(src - img).sum(2)[r].mean()
        tone = np.abs(blur3(src, 2) - want).sum(2)[hole & ok].mean()
        options.append((seam + (.5 if ribbed else 1.2) * tone + 150 * (1 - (hole & ok).sum() / hole.sum()), dx, src, ok))
    if row == 9:  # wide mudguard, narrow ribs: they just go on downwards
        options = []
    for _, dx, src, ok in sorted(options, key=lambda o: o[0]):
        now = left & ok
        img[now] = src[now]
        left &= ~now
        if not left.any():
            break
    source = usable & ~hole
    for y, x in sorted(zip(*np.where(left))):  # nothing fits: nearest at the same height, or else the pixel above
        for d in range(1, 1 if ribbed else 40):
            u, v = [x - d, x + d], [int(y - d * slope), int(y + d * slope)]
            hit = [(b, a) for a, b in zip(u, v) if 0 <= a < img.shape[1] and 0 <= b < img.shape[0] and source[b, a]]
            if hit:
                img[y, x] = img[hit[0]]
                break
        else:
            img[y, x] = img[y - 1, x]


def blur3(a, s):
    return np.stack([blur(a[..., k].astype(float), s) for k in range(3)], 2)


@lru_cache(None)
def body_zone(view):
    """Where a load space of any height can be, seen from this view: nothing in front of its front wall."""
    from spritekit import Part, box, solid
    return render([Part(box(0, 21, -4, 4, 1, 12), solid("grey", 5))], view)[1]


def extend(img, gap, body, new_cab, view):
    """What the older cab used to hide: continue the body along its length."""
    dx, dy = {2: (-1, 0), 3: (-2, -1), 4: (0, -1), 5: (2, -1), 6: (1, 0)}[view]
    h, w = gap.shape
    for y, x in zip(*np.where(gap)):
        u, v = x, y
        while 0 <= u < w and 0 <= v < h and gap[v, u]:
            u, v = u + dx, v + dy
        if 0 <= u < w and 0 <= v < h and body[v, u] and not new_cab[v, u]:
            img[y, x] = img[v, u]


def drop_specks(img, least=8):
    solid = np.pad(filled(img), 1).astype(int)
    near = solid[1:-1, :-2] + solid[1:-1, 2:] + solid[:-2, 1:-1] + solid[2:, 1:-1]
    spike = filled(img) & (near <= 1)
    spike[24:] = False  # only on top of the roof
    img[spike] = (0, 0, 255)
    keep = drop_small(filled(img), least)
    img[~keep] = (0, 0, 255)


def cab_layer(generation, view, fit, wheels=True, **kw):
    # Fits are stored for views 1-3; for their mirror images only the shift changes sign.
    if view > 4 and "ox" in fit:
        fit = dict(fit, ox=-fit["ox"])
    if view > 4:
        fit = {k: -v if k in ("kx", "wy") else v for k, v in fit.items()}
    return render(CABS[generation](view, wheels), view, matrix=view_matrix(view, 27.6, **fit), **kw)


def cab_guide(generation, view):
    """The cab at 1x. The body hides less of it on flatbeds."""
    out = np.full_like(cell(64, generation, FLATBEDS[0], view), 0)
    out[...] = (0, 0, 255)
    for s in (FLATBEDS[0], ("", 0, 0)) if view in AWAY else (("", 0, 0),):
        m = cab_mask(64, generation, s, view)
        out[m] = cell(64, generation, s, view)[m]
    return out


def draw_cab(args):
    generation, view = args
    return cab_layer(generation, view, CAB_FIT[generation][view], view in (0, 4), seed=20 + min(view, 8 - view),
                     guide=cab_guide(generation, view), follow=.55, lift=LIFT[generation].get(view, 0))


def recolour(img, sprite, view, changed):
    """Arctic coal lorry: wood where the temperate one is metal. Learn the colours from upstream's pair."""
    plain = ("", *sprite[1:])
    a, b = cell(256, "first", plain, view), cell(256, "first", sprite, view)
    grey = (ramp_values(a)[0] == GREY) & (a != b).any(2)
    for shade in {tuple(c) for c in img[changed]}:
        if len(set(shade)) > 1:
            continue
        d = np.abs(a[grey][:, 0] - shade[0])
        near = b[grey][d == d.min()]
        colours, n = np.unique(near, axis=0, return_counts=True)
        img[changed & (img == shade).all(2)] = colours[n.argmax()]


def draw_body(sprite, view, generation, new_cab):
    old4, new1 = cell(256, "first", sprite, view), cell(64, generation, sprite, view)
    if sprite[0] == "_arctic" and sprite[2] == 0:
        new1 = cell(64, generation, ("", *sprite[1:]), view)
    cab4 = cab_mask(256, "first", sprite, view)
    body = filled(old4) & ~cab4
    img = np.full_like(old4, 0)
    img[...] = (0, 0, 255)
    img[body] = old4[body]
    if sprite[2] in (7, 8) and view in (1, 7):  # ends of planks that used to show under the older cab
        x, _ = grid(view)
        scrap = body & ((x > 15.9) if view == 1 else (x < 6.1)) & (old4[..., 0] > old4[..., 2] + 20)
        img[scrap] = (0, 0, 255)
        body &= ~scrap
    if view in PANEL:
        colour, guard = shared_mudguard(view, sprite[2] in TANDEM)
        guard = guard & body & (old4 == colour).all(2)
        if sprite[2] == 0:
            blue = body & (ramp_values(old4)[0] == CC)
            coal_mudguards(img, blue, new1, view)
            if sprite[0]:
                x = grid(view)[0]
                recolour(img, sprite, view, blue & ~((x >= PANEL[view][0]) & (x < PANEL[view][1])))
        else:
            # Wheels, lights and the bumper are no side of a body.
            side = body & ~widen((old4[..., 0] > 40) & (old4[..., 1:] == 0).all(2), 2)
            x, y = grid(view)
            cx, _ = rear_wheels(view, sprite[2] in TANDEM)
            top = np.argwhere(guard)[:, 0].min() / 4
            side &= (np.abs(x - cx) > (4.6 if sprite[2] in TANDEM else 2.8)) | (y < top + .3)
            fill_from_side(img, guard, side & ~foreign(old4, sprite), view, new1, sprite[2])
    if view not in AWAY:
        extend(img, cab4 & ~new_cab & body_zone(view), body, new_cab, view)
    return img, body, cab4


def draw(args):
    generation, sprite, view, (cab, in_cab) = args
    img, body, cab4 = draw_body(sprite, view, generation, in_cab)
    top = in_cab & ~body if view in AWAY else in_cab
    img[top] = cab[top]
    if view not in (0, 4):
        old4 = cell(256, "first", ("", 0, 0), view)
        ramp, _ = ramp_values(old4)
        x, y = grid(view)
        cx, cy, rx, ry, move = FRONT_WHEEL[min(view, 8 - view)]
        if view > 4:
            cx, move = CELLS[view][1] - cx, -move
        wheel = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1
        wheel &= filled(old4) & (ramp == GREY)
        img[np.roll(wheel, move * 4, 1)] = old4[wheel]
    drop_specks(img)
    return img.astype(np.uint8)


def fit_view(args):
    generation, view = args
    want = filled(cab_guide(generation, view))
    body1 = filled(cell(64, generation, FLATBEDS[1], view)) & ~want

    def f(o):
        m = cab_layer(generation, view, o, zoom=2, ss=1)[1]
        big = np.ones((2, 2))
        if view in AWAY:
            m = m & ~(np.kron(body1, big) > 0)
        w = np.kron(want, big) > 0
        return (m & w).sum() / (m | w).sum()
    o = {"kz": -.12} if view % 2 else {}  # heights are squashed less in the cab than in the body
    best = start = f(o)
    # Stretching happens around the middle of the cab, so that it does not also move it.
    moves = [{"oy": .5}, {"ky": .03, "oy": -.03 * 24}, {"kz": .05, "oy": .05 * 5}]
    if view not in (0, 4):
        moves += [{"ox": .5}, {"kx": .05, "ox": -.05 * 24}, {"kx": .05, "ox": -.05 * 24, "ky": -.025 if view < 2 else .025, "oy": .025 * 24 * (1 if view < 2 else -1)},
                  {"wx": .04}, {"wy": .04}]
    size = 1.0
    for _ in range(6):
        for move in moves:
            for sign in (size, -size):
                while True:
                    n = dict(o)
                    for k, d in move.items():
                        n[k] = n.get(k, 0) + sign * d
                    v = f(n)
                    if v <= best + 1e-4:
                        break
                    o, best = n, v
        size *= .6
    return view, start, best, {k: round(float(v), 3) for k, v in o.items()}


def empty_sheet(one):
    """Same frame as the 1x sheet: blue cells on white."""
    out = np.kron(np.where((one == [255, 255, 255]).all(2)[..., None], 255, [0, 0, 255]), np.ones((4, 4, 1))).astype(np.uint8)
    for r in range(out.shape[0] // 96):
        for c in range(3):
            for x, w, h in CELLS:
                a = one[1 + r * 24:1 + r * 24 + h, x + c * 174:x + c * 174 + w]
                if not (a == 255).all():
                    out[(1 + r * 24) * 4:(1 + r * 24 + h) * 4, (x + c * 174) * 4:(x + c * 174 + w) * 4] = (0, 0, 255)
    return out


if __name__ == "__main__":
    generations = [g for g in CABS if g in sys.argv] or list(CABS)
    with Pool(12) as pool:
        for g in generations:
            if "--fit" in sys.argv:
                for view, a, b, o in pool.imap(fit_view, [(g, v) for v in range(5)]):
                    print(f"    {view}: {o},  # {a:.3f} -> {b:.3f}")
                continue
            cabs = pool.map(draw_cab, [(g, v) for v in range(8)], 1)
            jobs = [(g, s, v, cabs[v]) for s in SPRITES for v in range(8)]
            cells = pool.map(draw, jobs, 4)
            theirs = {tuple(c) for k in CLIMATES for c in np.unique(sheet(256, "first", k).reshape(-1, 3), axis=0)}
            for climate in CLIMATES:
                out = empty_sheet(sheet(64, g, climate))
                for (_, (k, block, r), v, _), img in zip(jobs, cells):
                    if k == climate:
                        x, w, h = CELLS[v]
                        x += block * 174
                        out[(1 + r * 24) * 4:(1 + r * 24 + h) * 4, x * 4:(x + w) * 4] = img
                new = {tuple(c) for c in np.unique(out.reshape(-1, 3), axis=0)} - theirs - {c for t in RAMPS.values() for c in t}
                name = f"road_lorries_{g}generation{climate}_32bpp.png"
                print(name, "colours that upstream does not use:", len(new))
                Image.fromarray(out).save(V / "256" / name)
