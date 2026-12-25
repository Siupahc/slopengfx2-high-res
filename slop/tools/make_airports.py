#!/usr/bin/env python3
"""Airports at 4x: sources for upstream's own build steps.

Buildings become `*_shape.png` (see shapekit.py), the ground becomes `airport_*_overlayalpha.png` and friends, which
`roadrail_terrainoverlay.py` lays over the grass of every climate.

Usage: python slop/tools/make_airports.py
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "slop/tools"), str(ROOT / "slop/models")]
import airfield_effects  # noqa: E402
import airports  # noqa: E402
import shapekit  # noqa: E402

STATIONS = ROOT / "graphics/stations/general"
INFRA = ROOT / "graphics/infrastructure"
BLUE, WHITE = (0, 0, 255), (252, 252, 252)
Y, X = np.mgrid[0:128, 0:256]
A = ((X + .5 - 128) + 2 * (Y + .5)) / 2  # from the top corner of the tile to the right one, 0 to 128
B = (2 * (Y + .5) - (X + .5 - 128)) / 2  # to the left one


def small(name):
    return np.asarray(Image.open(INFRA / f"64/{name}.png").convert("RGBA"))


def lights(name, folder, out):
    """Upstream's lamps, which blink through palette animation, at the same places."""
    path = folder / f"64/{name}_overlaynormal.png"
    a = np.asarray(Image.open(path).convert("RGBA"))
    big = np.zeros((a.shape[0] * 4, a.shape[1] * 4, 4), np.uint8)
    for y, x in zip(*np.where((a[..., 3] > 0) & (a[..., 2] == 0) & (a[..., 0] > 0))):
        out(big, x, y, tuple(a[y, x]), x + 1 < a.shape[1] and tuple(a[y, x + 1]) == tuple(a[y, x]), tuple(a[y, x - 1]) == tuple(a[y, x]))
    return big


# --- Ground ---
def blur(a, r):
    return np.asarray(Image.fromarray(np.uint8(np.clip(a, 0, 255))).filter(ImageFilter.GaussianBlur(r))).astype(float)


def asphalt(rng, tone=97):
    """Fine grain, clumps of two to four pixels and a few dark specks: the owner found the plain grain of the roads too smooth
    on such a wide surface. Faint wide stains end before the edge of the tile."""
    stain = blur(rng.integers(0, 256, X.shape), 7) - 127.5
    inside = np.clip(np.minimum(np.minimum(A, 128 - A), np.minimum(B, 128 - B)) / 16, 0, 1)
    def clumps(radius, spread):
        n = blur(rng.integers(0, 256, X.shape), radius) - 127.5
        return n * spread / n.std()

    speck = np.minimum(clumps(.8, 1) + 1.9, 0) * 9
    return tone + rng.normal(0, 3.6, X.shape) + clumps(.9, 4.2) + clumps(2.2, 1.6) + speck + stain * .4 * inside


def paint_line(g, where, rng):
    """White paint, slightly worn."""
    g[where] = 246 + rng.normal(0, 4, where.sum())


def runway(rng, end=False):
    g = asphalt(rng)
    edge = np.minimum(A, 124 - A)
    g -= 34 * np.clip(1 - (edge - 2) / 16, 0, 1) * (1 + .25 * np.sin(B / 128 * 2 * np.pi * 3))
    g[(A > 124) | (A < 1)] -= 3
    if end:
        for k in range(4):
            a = 19 + 23 * k
            paint_line(g, (A >= a) & (A < a + 14) & (B >= 30) & (B < 98), rng)
    else:
        for b in (6, 70):
            paint_line(g, (A >= 58) & (A < 64) & (B >= b) & (B < b + 44), rng)
    return g


def lamp_base(g, lamps):
    """A light collar round every lamp of the tile, with a dark gap."""
    for y, x in {(y // 4 * 4 + 1.5, x // 4 * 4) for y, x in zip(*np.where(lamps[..., 3] > 0))}:
        d = np.hypot((X + .5 - x - 2) / 6, (Y + .5 - y - .5) / 3.4)
        g[d < 1] = np.where(Y < y, 178, 140)[d < 1]
        g[d < .72] = 50


def lamp(big, x, y, c, right, left):
    """Two 1x pixels side by side make one lamp."""
    if not left:
        x0 = x * 4 + (1 if right else 0)
        big[y * 4 + 1:y * 4 + 3, x0:x0 + (6 if right else 4)] = c
        big[y * 4:y * 4 + 4, x0 + 1:x0 + (5 if right else 3)] = c


def modern(rng):
    a1 = small("airport_modern_overlayalpha")
    n = a1.shape[1] // 65
    yellow = lights("airport_modern", INFRA, lamp)
    sheet = np.full((132, n * 260 + 4, 4), 255, np.uint8)
    diamond = (A > -.3) & (A < 128.3) & (B > -.3) & (B < 128.3)
    road = np.asarray(Image.open(INFRA / "256/road_noline_overlayalpha.png").convert("RGB"))[4:131, 524:780]
    diamond[:127] = (road != BLUE).any(2)
    diamond[127] = False
    for k in range(n):
        g, seen, flip = asphalt(rng), np.ones(X.shape, bool), 16 <= k <= 20
        if k == 0:
            pass
        elif k == 1:
            d = np.minimum(np.minimum(A, 128 - A), np.minimum(B, 128 - B))
            gap = ((np.abs(A - 64) < 6) | (np.abs(B - 64) < 6))
            g -= 10 * np.clip(1 - d / 12, 0, 1)
            paint_line(g, (d >= 12) & (d < 18.5) & ~gap, rng)
        elif k in (6, 20):
            g = runway(rng, True)
        elif 2 <= k <= 5 or flip:
            g = runway(rng)
        elif k == 21:
            seen, g = pad(g, rng)
        elif k == 22:
            seen = (A >= 36) & (A < 44) & (B >= 30) & (B < 90) | (A >= 74) & (A < 82) & (B >= 30) & (B < 90) | (A >= 36) & (A < 82) & (B >= 56) & (B < 64)
            paint_line(g, seen, rng)
        else:  # grass beside a taxiway: upstream's outline, frayed
            part = a1[1:33, k * 65 + 1:k * 65 + 65]
            grass = np.kron((part[..., 3] < 128), np.ones((4, 4), bool))
            # Outside the tile the 1x sheet is solid blue; carry the edge on there so that fraying works.
            out = np.kron((part[..., :3] == BLUE).all(2) & (part[..., 3] > 0), np.ones((4, 4), bool))
            far = blur(np.where(grass, 255, 0), 9) / np.maximum(blur(np.where(out, 0, 255), 9), 1)
            g -= 44 * np.clip(far * 1.9, 0, 1) + 8 * (far > .3)
            edge = np.where(out, 0, 1) * (blur(np.where(grass, 255, 0), 1.2) / 255)
            seen = ~(grass & (edge > .55 + .35 * (rng.random(X.shape) - .5) * 2)) if k < 23 else np.zeros(X.shape, bool)
        if flip:
            g = g[:, ::-1]
        if k not in (21, 22):
            lamp_base(g, yellow[4:132, k * 260 + 4:k * 260 + 260])
        tile = np.dstack([np.uint8(np.clip(g, 0, 255))] * 3 + [np.where(seen, 255, 0)])
        keep = diamond
        if k in (21, 22):  # these two lie on something else
            tile[~seen] = (*BLUE, 255)
        if k in (23, 24):
            half = X >= 126 if k == 23 else X < 130
            keep = diamond & half
        tile[~keep] = (*BLUE, 255)
        sheet[4:132, k * 260 + 4:k * 260 + 260] = tile
        lamps = yellow[4:132, k * 260 + 4:k * 260 + 260]
        ok = lamps[..., 3] > 0
        sheet[4:132, k * 260 + 4:k * 260 + 260][ok] = lamps[ok]
    # Light and dark rims on the grass: upstream's own, enlarged softly.
    s = small("airport_modern_overlayshading")
    s = np.asarray(Image.fromarray(s).resize((s.shape[1] * 4, s.shape[0] * 4), Image.BICUBIC)).copy()
    s = s[:132, :n * 260 + 4]
    s[sheet[..., 3] > 0] = 0  # only the grass gets them
    return {"airport_modern_overlayalpha": sheet, "airport_modern_overlaynormal": yellow, "airport_modern_overlayshading": s}


def rings(x, y, r):
    """Paint of a round landing pad: a broken line at its rim, a ring inside it. Gives the distance from the middle as well."""
    d, t = np.hypot(x / r, y / r * 2), np.degrees(np.arctan2(y * 2, x)) % 360
    return d, (d < 1) & (d > .925) & (t % 20 < 12) | (d < .65) & (d > .565) & (np.minimum(t % 90, 90 - t % 90) < 34)


def pad(g, rng):
    d, white = rings(X + .5 - 128, Y + .5 - 62, 76)
    g -= 14 * np.clip((d - .7) / .3, 0, 1)
    paint_line(g, white, rng)
    return d < 1, g


def smooth(a, r=2.2):
    return blur(np.kron(np.where(a, 255, 0), np.ones((4, 4))), r) / 255


def old_ground(rng):
    """The grass field: muddy tracks where aircraft roll, tarmac tiles with weeds in their cracks."""
    a1 = small("airport_old_overlayalpha")
    n = a1.shape[1] // 65
    sheet = np.full((132, n * 260 + 4, 4), 255, np.uint8)
    road = np.asarray(Image.open(INFRA / "256/road_noline_overlayalpha.png").convert("RGB"))[4:131, 524:780]
    diamond = np.zeros(X.shape, bool)
    diamond[:127] = (road != BLUE).any(2)
    for k in range(n):
        part = a1[1:33, k * 65 + 1:k * 65 + 65].astype(int)
        colour, alpha = part[..., :3], part[..., 3]
        out = (colour == BLUE).all(2) & (alpha > 0)
        mud = (alpha > 0) & ~out & (colour[..., 0] > colour[..., 2] + 20)
        dark = mud & (alpha > 200)
        tarmac = (alpha > 128) & ~out & ~mud
        rough = blur(rng.integers(0, 256, X.shape), 1.1)  # clumps of soil, not single grains
        rough = np.argsort(np.argsort(rough.ravel())).reshape(X.shape) / rough.size  # even spread from 0 to 1
        fine = blur(np.where(rng.random(X.shape) > .5, 255, 0), .6) / 127.5 - 1
        tile = np.zeros((128, 256, 4))
        if tarmac.sum() > 200:
            grass = smooth(~tarmac & ~out & ~mud) / np.maximum(smooth(~out), .05)
            near = blur(np.where(grass > .5, 255, 0), 9) / np.maximum(blur(np.kron(np.where(out, 0, 255), np.ones((4, 4))), 9), 1)
            g = asphalt(rng) - 44 * np.clip(near * 1.9, 0, 1)
            tile[..., :3] = g[..., None]
            tile[..., 3] = np.where(grass + .3 * fine < .55, 255, 0)
            crack = smooth(dark, 1.5) > .3 + .3 * rough
            tile[crack] = (64, 40, 12, 255)
            tile[crack & (fine > .25)] = (88, 52, 12, 255)
        else:
            # Upstream's faint mud covers only part of the grass, so ours is scattered in clumps.
            wide = blur(np.kron(np.where(mud, np.minimum(alpha * 1.3 + 25, 255), 0), np.ones((4, 4))), 2.2) / 255
            deep = smooth(dark, 1.8)
            tile[wide > .08 + .8 * rough] = (92, 64, 24, 255)
            tile[(wide > .08 + .8 * rough) & (fine > .1)] = (80, 52, 16, 255)
            tile[deep > .25 + .5 * rough] = (68, 40, 8, 255)
            tile[deep > .55 + .5 * rough] = (52, 28, 4, 255)
        tile[~diamond] = (*BLUE, 255)
        sheet[4:132, k * 260 + 4:k * 260 + 260] = np.uint8(np.clip(tile, 0, 255))
    s = small("airport_old_overlayshading")
    s = np.asarray(Image.fromarray(s).resize((s.shape[1] * 4, s.shape[0] * 4), Image.BICUBIC)).copy()[:132, :n * 260 + 4]
    s[sheet[:s.shape[0], :s.shape[1], 3] > 0] = 0
    return {"airport_old_overlayalpha": sheet, "airport_old_overlayshading": s}


def round_shade(parts, shape):
    """Overlay that rounds off cylinders: dark on the left, light on the right. parts: (mask, middle, half width)."""
    out = np.zeros((*shape, 4), np.uint8)
    for seen, x, r in parts:
        d = np.clip((np.arange(shape[1]) + .5 - x) / r, -1, 1)
        v = np.broadcast_to(np.uint8(128 + 120 * np.sin(d * 1.5 - .2)), shape)
        out[seen] = np.dstack([v, v, v, np.full(shape, 255, np.uint8)])[seen]
    return out


def old_and_heliport():
    big, source = STATIONS / "256", STATIONS / "64"
    c = airports.oldairport()
    sheet = shapekit.sheet(source / "oldairport_multitile_shape.png", {(1, 1): c}, swap=True)
    sheet.save(big / "oldairport_multitile_shape.png")
    shapekit.sheet(source / "oldairport_multitile_base_shape.png", {(1, 1): airports.oldairport_base()}).save(big / "oldairport_multitile_base_shape.png")
    yy, xx = np.mgrid[0:sheet.height, 0:sheet.width]
    tank = (xx > 4 + 434) & (yy > 4 + 65) & (yy < 4 + 167) & (np.abs(xx + .5 - 470) < 30)
    tank &= yy < 4 + 151 + 15 * np.sqrt(np.clip(1 - ((xx + .5 - 470) / 30) ** 2, 0, 1))
    Image.fromarray(round_shade([(tank, 470, 30)], tank.shape)).save(big / "oldairport_multitile_overlayshading.png")
    # Which pixel belongs to which sprite: three tiles, and what stands above the third one.
    small_mask = Image.open(source / "oldairport_multitile_tilemask.png").convert("RGB")
    mask = np.zeros((c.h, c.w), int)
    tiles = [airports.tile_mask(c, 128 * k, 260 - 64 * k) for k in range(3)]
    first = [np.argmax(t, 0) for t in tiles]
    for k, x0, x1 in ((0, 0, 128), (1, 128, 256)):
        above = (c.px >= x0) & (c.px < x1) & (c.py < first[k])
        mask[above | tiles[k]] = k + 1
        if k:
            mask[(c.px >= x0) & (c.px < x1) & (c.py < 260 - 64 * 0 + 64) & ~tiles[0] & (c.py < first[0])] = 2
    right = c.px >= 256
    mask[right & (c.py < np.where(c.px < 384, first[1], 999)) & (c.py < np.where(tiles[2].any(0), first[2], 0))] = 4
    mask[tiles[2]] = 3
    # The template moves the fourth sprite by 15 pixels where 16 are right. A few pixels lower down make up for it.
    mask[196:199, 508:] = 4
    old = np.kron(np.asarray(small_mask), np.ones((4, 4, 1), np.uint8))
    out = old.copy()
    out[4:4 + c.h, 4:4 + c.w] = np.stack([mask * 16, mask * 16, np.where(mask, mask * 16, 255)], 2)
    print("tile mask agrees with 1x on", round(float((out == old).all(2).mean()), 3))
    Image.fromarray(np.uint8(out)).save(big / "oldairport_multitile_tilemask.png")

    c = airports.heliport()
    sheet = shapekit.sheet(source / "heliport_shape.png", {(1, 1): c})
    sheet.save(big / "heliport_shape.png")
    shapekit.sheet(source / "heliport_base_shape.png", {(1, 1): airports.heliport_base()}).save(big / "heliport_base_shape.png")
    yy, xx = np.mgrid[0:sheet.height, 0:sheet.width]
    top = c.fy - 48 - 244 + 4
    d, white = rings(xx + .5 - 152, yy + .5 - top, 76)
    lamps = lights("heliport", STATIONS, lamp)
    rim = (np.hypot((xx + .5 - 152) / 80, (yy + .5 - top) / 40) > 1) & (np.abs(xx + .5 - 152) < 80) & (yy > top)
    rim &= yy < top + 18 + 40 * np.sqrt(np.clip(1 - ((xx + .5 - 152) / 80) ** 2, 0, 1))
    over = np.zeros((*white.shape, 4), np.uint8)
    over[white] = (252, 252, 252, 255)
    lit = lamps[:over.shape[0], :over.shape[1]]
    over[lit[..., 3] > 0] = lit[lit[..., 3] > 0]
    Image.fromarray(over).save(big / "heliport_overlaynormal.png")
    Image.fromarray(round_shade([(rim, 152, 80)], rim.shape)).save(big / "heliport_overlayshading.png")


def main():
    rng = np.random.default_rng(2633)
    big = STATIONS / "256"
    source = STATIONS / "64"
    shapekit.sheet(source / "modernairport_shape.png", {k: f() for k, f in airports.BUILDINGS.items()}).save(big / "modernairport_shape.png")
    for old, name in ((False, "modernairdepots"), (True, "oldairdepots")):
        cells = airports.hangars(old)
        shapekit.sheet(source / f"{name}_shape.png", cells, swap=old).save(big / f"{name}_shape.png")
        mask = np.kron(np.asarray(Image.open(source / f"{name}_regionmask.png").convert("RGB")), np.ones((4, 4, 1), np.uint8))
        for (x, y), c in cells.items():
            part = mask[y * 4:y * 4 + c.h, x * 4:x * 4 + c.w]
            marks = c.marks[:, ::-1] if c.flip else c.marks
            part[(marks == 1) & (part == 32).all(2)] = 16
            part[(marks == 2)] = 32
        Image.fromarray(mask).save(big / f"{name}_regionmask.png")

    def beacon(out, x, y, c, right, left):
        out[y * 4:y * 4 + 4, x * 4:x * 4 + 3] = c
    red = lights("modernairport", STATIONS, beacon)
    Image.fromarray(red).save(big / "modernairport_overlaynormal.png")
    old_and_heliport()
    effects = ROOT / "graphics/effects"
    for name, draw, n, w in (("airport_windsock", airfield_effects.windsock, 4, 128), ("airport_radar", airfield_effects.radar, 12, 160)):
        airfield_effects.sheet(Image.open(effects / f"64/{name}_32bpp.png"), draw, n, w).save(effects / f"256/{name}_32bpp.png")
    for name, a in {**modern(rng), **old_ground(rng)}.items():
        Image.fromarray(np.uint8(a)).save(INFRA / f"256/{name}.png")


if __name__ == "__main__":
    main()
