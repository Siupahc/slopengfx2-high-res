#!/usr/bin/env python3
"""What was left without a 4x image: buoy, road works, aqueduct, extra bridge legs.

Usage: python slop/tools/make_oddments.py [--board PREFIX]    PREFIX_buoy.png and so on show the 1x over ours
Upstream's own 256/aqueduct and 256/extra_legs are only enlarged 1x images that no pnml file uses. They stay untouched: ours are
called *_slop_32bpp.png. As much as possible comes from upstream: water, concrete, bare earth, and three of the four legs.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "slop/tools"), str(ROOT / "slop/models")]
from cellboard import BLANK, filled  # noqa: E402
from oddments import bulldozer, buoy  # noqa: E402
from pixelkit import RAMPS  # noqa: E402
from spritekit import blur  # noqa: E402

G = ROOT / "graphics"
GREY = np.array(RAMPS["grey"])


def load(name):
    return np.asarray(Image.open(G / name).convert("RGB")).astype(int)


def write(img, name):
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(G / name)


def grow(a):
    return np.kron(a, np.ones((4, 4, 1), int))


def over(under, top):
    return np.where(filled(top)[..., None], top, under)


def frame(one):
    """The white lines between the cells, four times as large."""
    big = grow(one)
    big[(big != 255).any(-1)] = BLANK
    return big


# --- buoy ---
def buoys():
    img = np.pad(buoy(), ((0, 3), (0, 0), (0, 0)), mode="edge")
    out = {}
    for name in ("universal_bouy", "universal_bouyonly"):
        sheet = frame(load(f"terrain/64/{name}_32bpp.png"))
        cell = sheet[4:131, 4:260]
        if name == "universal_bouy":
            cell[...] = load("terrain/256/universal_watertile_32bpp.png")[4:131, 4:260]
        cell[...] = over(cell, img[:127])
        write(sheet, f"terrain/256/{name}_32bpp.png")
        write(sheet, f"terrain/256/{name}_palmask.png")  # the foam and the water are animated: keep these colours exactly
        out[name] = sheet
    return out


# --- road works ---
def detail(tile, s=5.0):
    """Light and dark of a texture around its own mean."""
    on = filled(tile) & (tile != 255).any(-1)
    v = tile.sum(-1) / 3.0
    mean = blur(v * on, s) / np.maximum(blur(on * 1.0, s), 1e-6)
    return np.where(on, v / np.maximum(mean, 1), 1)


def barrier(img, x0, y0, flip):
    """A trestle 16 pixels (1x) long that climbs to the right: red frame, white and red braces, rubber feet."""
    h, w = img.shape[:2]
    y, x = np.mgrid[0:h, 0:w]
    if flip:
        x = w - 1 - x
    u = x - 4 * x0  # along, in 4x pixels
    v = y - (4 * y0 - np.floor(u / 2))  # down from the top rail
    on = (u >= 0) & (u < 72)
    red = np.array([(128, 0, 0), (160, 0, 0), (196, 0, 0), (224, 0, 0), (252, 0, 0), (252, 52, 52)])
    white = GREY[[7, 9, 11, 13]]
    low = 1 if flip else 0  # this side is turned away from the light
    k = u % 32
    # braces: a zigzag between the rails, white up, red down
    up, down = np.abs(k + (v - 4) * 1.0 - 14) < 3.6, np.abs(k - (v - 4) * 1.0 - 16) < 3.6
    for where, ramp in ((up, white), (down, red[1:5])):
        w_ = on & (v >= 4) & (v < 17) & where
        img[w_] = ramp[2 - low]
        img[w_ & ~np.roll(w_, 1, 0)] = ramp[3 - low]
        img[w_ & ~np.roll(w_, -1, 0)] = ramp[0]
    for a, b in ((0, 4), (16, 20)):
        rail = on & (v >= a) & (v < b)
        img[rail] = red[3 - low]
        img[on & (v == a)] = red[5 - low]
        img[on & (v == b - 1)] = red[1]
    for at in (0, 32, 68):
        post = on & (u >= at) & (u < at + 4) & (v >= 0) & (v < 20)
        img[post] = red[2 - low]
        img[post & (u == (at if not flip else at + 3))] = red[4 - low]
        img[post & (u == (at + 3 if not flip else at))] = red[0]
    foot = on & (v >= 20) & (v < 24) & ((u % 16) < 7)
    img[foot] = GREY[1]
    img[foot & (v == 20)] = GREY[2]
    img[foot & (v == 23)] = GREY[0]


def earth(one, texture):
    """The dug-up strip: tones of the 1x, the crumbs of upstream's bare ground, and an edge along the 2:1 lines."""
    brown = filled(one) & (one[..., 0] > one[..., 1] * 1.6) & (one[..., 1] > one[..., 2] * 1.6) & (one[..., 2] < 40) & (one[..., 1] > 3)
    v = one[..., 0].astype(float)
    big, on = np.kron(v * brown, np.ones((4, 4))), np.kron(brown * 1.0, np.ones((4, 4)))
    tone = blur(big, 2.6) / np.maximum(blur(on, 2.6), 1e-6)
    y, x = np.mgrid[0:tone.shape[0], 0:tone.shape[1]]
    tone = np.rint(tone / 11) * 11 * np.clip(1 + 1.5 * (texture - 1), .8, 1.25)
    # clods: light on top, dark underneath, larger ones where the 1x is rough
    rows = np.floor(y / 7).astype(int)
    cols = np.floor((x + (rows % 2) * 5) / 11).astype(int)
    pick = (cols * 73 + rows * 151 + cols * rows * 31) % 97
    mx = cols * 11 - (rows % 2) * 5 + 3 + pick % 6
    my = rows * 7 + 2 + (pick // 7) % 4
    size = 1.2 + (pick % 5) * .62
    d = np.hypot((x + .5 - mx) / 1.5, y + .5 - my) / size
    clod = (d < 1) & (pick < 74)
    tone = np.where(clod, tone + 13, tone)
    tone = np.where(clod & ~np.roll(clod, 1, 0), tone + 16, tone)
    tone = np.where(~clod & np.roll(clod, 1, 0), tone - 26, tone)
    return np.maximum(tone, 14), brown, x, y


def roadworks():
    one = load("infrastructure/64/road_reconstruction_32bpp.png")
    sheet = frame(one)
    ground = load("terrain/256/general_bridgetiles_32bpp.png")[4:131, 4:260]
    crumbs = detail(ground)
    for k, x0 in enumerate((1, 66)):
        small = one[1:32, x0:x0 + 64]
        flip = k == 1
        cell = sheet[4:4 + 124, 4 * x0:4 * x0 + 256]
        tone, brown, x, y = earth(small, crumbs[:124])
        if flip:
            x = 255 - x
        # The strip in tile units: a climbs to the right, b falls to the right. Read off the 1x.
        ys, xs = np.where(brown)
        cx, cy = x / 4 + .125, y / 4 + .125
        a, b = (cx / 2 - cy) / 2, (cx / 2 + cy) / 2
        bx = (63 - xs if flip else xs) + .5
        pa, pb = (bx / 2 - ys - .5) / 2, (bx / 2 + ys + .5) / 2
        zone = (a > pa.min() - .1) & (a < pa.max() + .1) & (b > pb.min() - .1) & (b < pb.max() + .1)
        wave = .22 * np.sin(b * 5.1) + .16 * np.sin(b * 11.3 + 1)
        zone &= (a > pa.min() + .1 + wave) & (a < pa.max() - .1 + wave * .6)
        rgb = tone[..., None] * np.array([1, .505, .2])
        cell[zone] = np.rint(rgb).astype(int)[zone]
        lip = zone & ~np.roll(zone, -1, 0)
        cell[lip] = np.rint(cell[lip] * .6).astype(int)
        red = filled(small) & ~brown
        ys, xs = np.where(red & (small[..., 0] > 200) & (small[..., 1] == 0))
        if flip:
            xs = 63 - xs
        far = min(zip(xs, ys))  # left end of the far one: its top left pixel
        left = min(ys[xs == far[0]])
        barrier(cell, far[0], left, flip)
        right = xs >= xs.max() - 1
        barrier(cell, xs.max() - 17, ys[right].min() + 8.5, flip)
    for k, (x0, y0) in enumerate(((131, 1), (151, 1), (131, 17), (151, 17))):
        sheet[4 * y0:4 * y0 + 60, 4 * x0:4 * x0 + 76] = bulldozer((1, 3, 5, 7)[k])
        sheet[4 * y0 + 59:4 * y0 + 60, 4 * x0:4 * x0 + 76] = BLANK
    write(sheet, "infrastructure/256/road_reconstruction_32bpp.png")
    return one, sheet


# --- aqueduct ---
WATER = [(32, 68, 112), (36, 72, 116), (40, 76, 120), (44, 80, 124), (48, 84, 128)]


def channel(posts, flip, sea, stone):
    """64 x 39 of canal on a bridge that climbs to the right. posts: where the railing stands, in tile units."""
    h, w = 156, 256
    img = np.empty((h, w, 3), int)
    img[:] = BLANK
    y, x = np.mgrid[0:h, 0:w]
    gx = 255 - x if flip else x
    cx, cy = (gx + .5) / 4, (y + .5) / 4
    y0 = 23.0

    def plane(z):
        return (cx / 2 - cy + y0 - z) / 2, (cx / 2 + cy - y0 + z) / 2
    edge, top = 2.6, 1.5
    a, b = plane(0)
    inside = (a >= 0) & (a < 16) & (b >= edge) & (b <= 16 - edge)
    shift = np.clip(y - int(4 * (y0 - 16)), 0, 126)
    img[inside] = sea[shift, x][inside]
    a1, b1 = plane(top)
    far, near = (a1 >= 0) & (a1 < 16) & (b1 >= 0) & (b1 < edge), (a1 >= 0) & (a1 < 16) & (b1 >= 16 - edge) & (b1 < 16)
    # the inner wall of the far kerb, wet along the water
    for z in np.arange(0, top + .01, .125):
        a2, b2 = plane(z)
        r = (a2 >= 0) & (a2 < 16) & (np.abs(b2 - edge) < .13) & ~far
        img[r] = GREY[1] if z > .3 else GREY[0]
        img[r & (a2 % .5 < .25) & (z > .3)] = GREY[3 if not flip else 2]
    # outside of the near kerb: ribbed concrete, darker below
    for z in np.arange(-2, top, .125):
        a2, b2 = plane(z)
        r = (a2 >= 0) & (a2 < 16) & (np.abs(b2 - 16) < .13) & ~near & (b1 >= 16)
        base = 1 if not flip else 2
        img[r] = GREY[base]
        rib = a2 % 1 < .5
        img[r & rib] = GREY[5 if not flip else 1]
        img[r & rib & (a2 % 1 < .12)] = GREY[6 if not flip else 2]
        if z < -1.5:
            img[r] = GREY[0]
        if z > top - .4:
            img[r] = GREY[3]
    kerb = far | near
    # upstream's slabs: both kerbs take them from inside the concrete tile, at the same phase
    move = np.where(near, -9.25, 4.125)
    sx, sy = np.floor(8 * (a1 + b1 + move)), np.floor(4 * (16 - a1 + b1 + move)) - 1
    slab = stone[np.clip(sy, 0, 126).astype(int), np.clip(sx, 0, 255).astype(int)]
    tone = 114 * np.clip(1 + .95 * (slab - 1), .72, 1.25)
    rim = kerb & ~np.roll(kerb, -1, 0)
    tone = np.where(rim, 148, tone)
    img[kerb] = np.rint(tone)[..., None].repeat(3, 2).astype(int)[kerb]
    img[kerb & (b1 < .14)] = GREY[4]
    img[kerb & (b1 >= 16 - edge) & (b1 < 16 - edge + .14)] = GREY[8]

    def spot(pa, pb, z):
        px, py = 4 * (2 * pa + 2 * pb), 4 * (y0 - pa + pb - z)
        return (255 - px if flip else px), py
    wood = [(64, 40, 4), (96, 60, 8), (116, 88, 28), (140, 108, 48)]
    for pb in (.6, 15.4):
        spans = [(p, q) for p, q in zip(posts[:-1], posts[1:])]
        for p, q in spans:
            for z in (6.0, 4.4, 2.8):
                (xa, ya), (xb, yb) = spot(p, pb, z), spot(q, pb, z)
                n = int(abs(xb - xa))
                for i in range(n + 1):
                    c, r = int(round(xa + (xb - xa) * i / n)), int(np.floor(ya + (yb - ya) * i / n))
                    if 0 <= c < 256 and 0 <= r < 154:
                        img[r, c] = GREY[12 if (i // 6) % 3 else 13]
                        img[r + 1, c] = GREY[8]
                        if z == 6.0:
                            img[r + 2, c] = GREY[6]
        for p in posts:
            c, r = spot(p, pb, top)
            c, r = int(np.clip(round(c), 2, 253)), int(round(r))
            for dx in range(-2, 2):
                tone = {-2: 1, -1: 2, 0: 1, 1: 0}[dx]
                img[max(r - 22 + (dx in (-2, 1)), 0):r + 1, c + dx] = wood[tone]
            img[max(r - 22, 0), c - 1:c + 1] = wood[3]
    return img


def pier(img, x0, y0, flip):
    """A square concrete column of 5 x 9; its top meets the slanted underside of the canal."""
    h, w = img.shape[:2]
    y, x = np.mgrid[0:h, 0:w]
    u, v = x - 4 * x0, y - 4 * y0
    on = (u >= 0) & (u < 20)
    bend = np.where(u < 10, u, 19 - u) // 2
    col = on & (v >= bend) & (v < 31 + bend)
    left = u < 10
    img[col] = GREY[1]
    img[col & left & (u % 4 >= 2)] = GREY[2]
    img[col & ~left] = GREY[5]
    img[col & ~left & (u % 4 >= 2)] = GREY[6]
    img[col & (u == 10)] = GREY[8]
    img[col & (u == 0)] = GREY[0]
    img[col & (u == 19)] = GREY[4]
    for at in (10, 21):  # cast joints
        img[col & (v == at + bend)] = GREY[0]
        img[col & ~left & (v == at + bend)] = GREY[3]
        img[col & ~left & (v == at + 1 + bend)] = GREY[7]
    shade = col & (v < bend + 3)
    img[shade] = np.maximum(img[shade] - 24, 16)


def aqueduct():
    one = load("bridges/64/aqueduct_32bpp.png")
    sheet = frame(one)
    sea = load("terrain/256/universal_watertile_32bpp.png")[4:131, 4:260].copy()
    dot = np.ones(sea.shape[:2], bool)  # no sparks: they would stand in a row on every tile
    for c in WATER:
        dot &= (sea != c).any(-1)
    sea[dot] = WATER[2]
    stone = detail(load("terrain/256/general_concretetiles_32bpp.png")[4:131, 4:260])
    rails = [(0, 4, 8), (0, 4, 8), (8, 12, 16), (8, 12, 16), (0, 4, 8, 12, 16), (0, 4, 8, 12, 16)]
    for k, posts in enumerate(rails):
        sheet[4:4 + 156, 4 + 260 * k:260 + 260 * k] = channel([.1 + .985 * p for p in posts], k % 2 == 1, sea, stone)
        sheet[4 + 155, 4 + 260 * k:260 + 260 * k] = BLANK
    for k in (6, 7):
        cell, small = sheet[4:160, 4 + 260 * k:260 + 260 * k], one[1:40, 1 + 65 * k:65 + 65 * k]
        cols = np.where(filled(small).any(0))[0]
        for group in np.split(cols, np.where(np.diff(cols) > 1)[0] + 1):
            rows = np.where(filled(small)[:, group].any(1))[0]
            pier(cell, group[0], rows[0], k == 7)
    write(sheet, "bridges/256/aqueduct_slop_32bpp.png")
    mask = np.zeros_like(sheet)
    for c in WATER:
        mask[(sheet == c).all(-1)] = c
    write(mask, "bridges/256/aqueduct_slop_palmask.png")
    return one, sheet


# --- legs ---
def round_leg():
    """The copper column of the suspension bridge, without the cables that hang on it there."""
    one, big = load("bridges/64/bridge_suspension_32bpp.png"), load("bridges/256/bridge_suspension_32bpp.png")
    want = load("bridges/64/extra_legs_32bpp.png")[1 + 258 + 93:1 + 258 + 103, 5:9]
    on, best = filled(want), None
    for y in range(one.shape[0] - 10):
        for x in range(2, one.shape[1] - 6):
            if (np.abs(one[y:y + 10, x:x + 4] - want).sum(-1)[on] < 12).all():
                clutter = filled(one[y:y + 10, x - 2:x]).sum() + filled(one[y:y + 10, x + 4:x + 6]).sum()
                if best is None or clutter < best[0]:
                    best = clutter, y, x
    return best, big


def legs():
    one = load("bridges/64/extra_legs_32bpp.png")
    sheet = frame(one)
    source = [("steelfast", 351, 7), ("wood", 351, 11), None, ("steelslow", 351, 7)]
    copper = np.array([(36, 4, 0), (64, 20, 8), (84, 28, 16), (108, 44, 28), (128, 56, 40), (148, 72, 56), (168, 92, 76), (184, 108, 88), (200, 128, 108)])
    for k, place in enumerate(source):
        if place:
            name, y, x = place
            leg = load(f"bridges/256/bridge_{name}_32bpp.png")[4 * y:4 * y + 40, 4 * x:4 * x + 16]
        else:  # upstream's tones of the column, but a plain shaft: that is all the 1x shows
            leg = np.empty((40, 16, 3), int)
            leg[:] = BLANK
            v, u = np.mgrid[0:40, 0:16]
            c = (u - 7.5) / 8
            bow = np.rint(3.4 * np.sqrt(np.clip(1 - c ** 2, 0, 1))).astype(int)
            on = (v >= 4 - bow) & (v < 36 + bow)
            tone = np.array([1, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 5])[u]
            leg[on] = copper[tone][on]
            cap = on & (v < 4 + bow)
            leg[cap] = copper[7]
            leg[on & (v == 4 + bow)] = copper[8]
            for at in (9, 26):  # collars
                r = on & (v >= at + bow) & (v < at + 3 + bow)
                leg[r] = copper[np.minimum(tone + 1, 8)][r]
                leg[on & (v == at + 3 + bow)] = copper[np.maximum(tone - 1, 0)][on & (v == at + 3 + bow)]
        for i in range(6):
            cell = one[1 + 129 * k:129 + 129 * k, 1 + 65 * i:65 + 65 * i]
            cols = np.where(filled(cell).any(0))[0]
            for group in np.split(cols, np.where(np.diff(cols) > 1)[0] + 1):
                top = np.where(filled(cell)[:, group].any(1))[0][0]
                y, x = 4 * (1 + 129 * k + top), 4 * (1 + 65 * i + group[0])
                sheet[y:y + 40, x:x + 16] = over(sheet[y:y + 40, x:x + 16], leg)
    write(sheet, "bridges/256/extra_legs_slop_32bpp.png")
    return one, sheet


if __name__ == "__main__":
    b, (r1, r4), (a1, a4), (l1, l4) = buoys(), roadworks(), aqueduct(), legs()
    if "--board" in sys.argv:
        prefix = sys.argv[sys.argv.index("--board") + 1]

        def show(one, big, name, zoom=1):
            img = np.vstack([grow(one), big]).astype(np.uint8)
            Image.fromarray(np.kron(img, np.ones((zoom, zoom, 1), np.uint8))).save(f"{prefix}_{name}.png")
        show(np.hstack([load(f"terrain/64/{n}_32bpp.png") for n in b]), np.hstack(list(b.values())), "buoy", 3)
        show(r1, r4, "road", 2)
        show(a1, a4, "aqueduct")
        show(l1[95:125], l4[380:500], "legs")
