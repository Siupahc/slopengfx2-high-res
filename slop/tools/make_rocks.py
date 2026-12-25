#!/usr/bin/env python3
"""Enlarges the painted rocks of the three mines (`*_base_overlayalpha.png`): goldmine, ironoremine, diamondmine.

The rocks are photo-like textures. What a rock of upstream looks like at 4x is known from the rough terrain tiles, which exist
at both zooms: every small piece of the 1x picture gets the fine detail of the terrain piece that looks most like it. Then the
result is corrected until it shrinks to exactly the 1x picture again. Pickets and pipes are taken out first and drawn anew.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "slop/tools")]
from groundkit import smooth  # noqa: E402

MINES = {"goldmine": ("arctic", 256, 147), "ironoremine": ("temperate", 256, 147), "diamondmine": ("tropical", 192, 95)}
PIPES = {"goldmine": [
    [(125, 26.5), (189, 59.5), (189, 62.2), (176, 74.5), (176, 79.7)],
    [(127.3, 25.1), (192, 57.8), (192, 63.3), (179, 75.5), (179, 80.7)],
    [(129.5, 23.8), (195, 56.2), (195, 64.5), (182, 76.5), (182, 81.8)],
    [(118.2, 33.9), (99.4, 43), (116.9, 52.2), (130, 77.5), (155.2, 90), (155.2, 96.4)],
    [(122.5, 35.6), (107, 43), (121.2, 50), (135, 77.5), (158.9, 89.4), (158.9, 94.7)],
    [(85, 69), (85, 79.3), (111.5, 91.7)], [(87.4, 68.2), (87.4, 77.2), (113.5, 89.9)]]}
GREY = np.array((.3, .59, .11))


def up(a):
    """Enlarges 4 times, smoothly."""
    a = np.asarray(a, np.float32)
    if a.ndim == 3:
        return np.dstack([up(a[..., k]) for k in range(a.shape[2])])
    return np.asarray(Image.fromarray(a).resize((a.shape[1] * 4, a.shape[0] * 4), Image.BICUBIC)).astype(float)


def down(a):
    h, w = a.shape[0] // 4, a.shape[1] // 4
    return a.reshape(h, 4, w, 4, *a.shape[2:]).mean((1, 3))


def spread(values, known):
    """Fills what is not known from its nearest known neighbours."""
    values, known = values.astype(float).copy(), known.copy()
    while not known.all():
        total, n = np.zeros(values.shape), np.zeros(known.shape)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            k = np.roll(known, (dy, dx), (0, 1))
            total += np.roll(values, (dy, dx), (0, 1)) * k[..., None]
            n += k
        new = ~known & (n > 0)
        if not new.any():
            break
        values[new] = total[new] / n[new][:, None]
        known |= new
    return values


def windows(a, r):
    p = np.pad(a, r, "edge")
    return np.stack([p[r + dy:r + dy + a.shape[0], r + dx:r + dx + a.shape[1]] for dy in range(-r, r + 1) for dx in range(-r, r + 1)], -1)


def examples():
    """Windows of terrain rocks at 1x and the fine detail that belongs to them at 4x."""
    keys, details = [], []
    for name in ("general_rockoverlay_alt", "temperate_groundtiles_rocks", "temperate_groundtiles_rocks_alt"):
        a, b = [np.asarray(Image.open(ROOT / f"graphics/terrain/{z}/{name}_32bpp.png").convert("RGB")).astype(float) for z in (64, 256)]
        b = b[:a.shape[0] * 4, :a.shape[1] * 4]
        small = down(b)  # their two zooms are not cut at the very same place
        rock = (small.max(2) - small.min(2) < 22) & (small.max(2) < 250) & (small.max(2) > 12)
        level = small @ GREY
        fine = b @ GREY - up(level)
        ok = windows(rock.astype(float), 1).min(-1) > 0
        ys, xs = np.nonzero(ok)
        keys.append(windows(level, 2)[ys, xs])
        # The piece of 4 by 4 pixels with a rim of 2.
        pieces = np.pad(fine, 2)
        details.append(np.stack([pieces[y * 4:y * 4 + 8, x * 4:x * 4 + 8] for y, x in zip(ys, xs)]))
    return np.concatenate(keys), np.concatenate(details)


def detail(level, where):
    """The fine detail for a 1x picture of brightness `level`."""
    keys, fine = examples()
    # Dark and light, soft and hard places are compared by their shape, the strength comes back afterwards.
    mean, power = keys.mean(1, keepdims=True), keys.std(1, keepdims=True) + 3
    keys = (keys - mean) / power
    ys, xs = np.nonzero(where)
    mine = windows(level, 2)[ys, xs]
    m, s = mine.mean(1, keepdims=True), mine.std(1, keepdims=True) + 3
    mine = (mine - m) / s
    out, weight = np.zeros((level.shape[0] * 4 + 4, level.shape[1] * 4 + 4)), np.full((level.shape[0] * 4 + 4, level.shape[1] * 4 + 4), 1e-6)
    ramp = np.array([.1, .35, .9, 1, 1, .9, .35, .1])
    ramp = np.outer(ramp, ramp)
    size = (keys ** 2).sum(1)
    for a in range(0, len(ys), 400):
        best = (size[None] - 2 * mine[a:a + 400] @ keys.T).argmin(1)
        for k, i in enumerate(best, a):
            y, x = ys[k] * 4, xs[k] * 4
            gain = np.clip(s[k, 0] / power[i, 0], .5, 1.8)
            out[y:y + 8, x:x + 8] += fine[i] * gain * ramp
            weight[y:y + 8, x:x + 8] += ramp
    return (out / weight)[2:-2, 2:-2]


def pickets(a):
    """Upright white lines that get darker downwards: [(x, y, colours)]."""
    rgb, found = a[..., :3].astype(int), []
    light = (rgb.max(2) - rgb.min(2) <= 14) & (a[..., 3] > 200)
    v = rgb.sum(2) / 3
    y = np.zeros(1)
    for x in range(1, a.shape[1] - 1):
        y = 0
        while y < a.shape[0]:
            if light[y, x] and v[y, x] > 165 and not (light[y, x - 1] and v[y, x - 1] > 165) and not (light[y, x + 1] and v[y, x + 1] > 165):
                n = 1
                while y + n < a.shape[0] and light[y + n, x] and v[y + n, x] < v[y + n - 1, x] - 4 and n < 6:
                    n += 1
                if n >= 3:
                    found.append((x, y, [float(t) for t in v[y:y + n, x]]))
                y += n
            else:
                y += 1
    return found


def pipe(rgb, alpha, path, r=1.2):
    """Draws a steel pipe with its shadow."""
    h, w = alpha.shape
    y, x = np.mgrid[:h, :w]
    x, y = (x + .5) / 4, (y + .5) / 4

    def near(path, dx=0., dy=0.):
        best, side, along, total = np.full(x.shape, 99.), np.zeros(x.shape), np.zeros(x.shape), 0.
        for (xa, ya), (xb, yb) in zip(path, path[1:]):
            xa, xb, ya, yb = xa + dx, xb + dx, ya + dy, yb + dy
            ex, ey = xb - xa, yb - ya
            n = np.hypot(ex, ey)
            t = np.clip(((x - xa) * ex + (y - ya) * ey) / n ** 2, 0, 1)
            u, v = x - xa - t * ex, y - ya - t * ey
            d = np.hypot(u, v)
            ok = d < best
            best, side, along = np.where(ok, d, best), np.where(ok, (.8 * u - .6 * v) / r, side), np.where(ok, total + t * n, along)
            total += n
        return best, side, along, total
    dark = near(path, -.3, .95)[0] < r + .1
    rgb[dark] = 6
    alpha[dark] = np.maximum(alpha[dark], 225)
    d, side, along, total = near(path)
    body = d < r
    tone = np.select([side > .75, side > .3, side > -.25, side > -.65], [144, 172, 140, 108], 78)
    joint = (along + 3) % 9
    tone = np.where(joint < .3, 58, np.where((joint < .6) & (side > -.3), 172, tone))
    rgb[body] = tone[body][:, None]
    alpha[body] = 255


def enlarge(name, look=None):
    climate, w, h = MINES[name]
    folder = ROOT / f"graphics/industries/{climate}"
    source = np.asarray(Image.open(folder / f"64/{name}_base_overlayalpha.png").convert("RGBA"))
    ground = np.asarray(Image.open(folder / f"256/{name}_base_shape.png").convert("RGB"))
    out = np.zeros((source.shape[0] * 4, source.shape[1] * 4, 4), np.uint8)
    done = {}
    for r in range(3):
        x0, y0 = 1, 1 + (h + 1) * r
        a = source[y0:y0 + h, x0:x0 + w].copy()
        a[(a[..., :3] == (0, 0, 255)).all(2)] = 0
        a[(a[..., :3] == 255).all(2) & (a[..., 3] == 255) & (np.arange(h)[:, None] > h)] = 0
        if a.tobytes() not in done:
            done[a.tobytes()] = one(name, a, ground[y0 * 4:(y0 + h) * 4, x0 * 4:(x0 + w) * 4])
        out[y0 * 4:(y0 + h) * 4, x0 * 4:(x0 + w) * 4] = done[a.tobytes()]
        if look and not r:
            b = Image.new("RGBA", (w * 4, h * 4), (120, 140, 80, 255))
            b.alpha_composite(Image.fromarray(done[a.tobytes()]))
            s = Image.new("RGBA", (w, h), (120, 140, 80, 255))
            s.alpha_composite(Image.fromarray(a))
            both = Image.new("RGB", (w * 4, h * 8))
            both.paste(s.resize((w * 4, h * 4), 0).convert("RGB"), (0, 0))
            both.paste(b.convert("RGB"), (0, h * 4))
            both.save(look)
            return
    Image.fromarray(out).save(folder / f"256/{name}_base_overlayalpha.png")


def one(name, a, ground):
    h, w = a.shape[:2]
    posts, paths = pickets(a), PIPES.get(name, ())
    v = a[..., :3].astype(int)
    away = np.zeros((h, w), bool)
    for x, y, tones in posts:
        away[y:y + len(tones) + 1, x] = (v[y:y + len(tones) + 1, x].max(1) - v[y:y + len(tones) + 1, x].min(1) <= 14)
    yy, xx = np.mgrid[:h, :w]
    for path in paths:
        for (xa, ya), (xb, yb) in zip(path, path[1:]):
            n = (xb - xa) ** 2 + (yb - ya) ** 2
            t = np.clip(((xx + .5 - xa) * (xb - xa) + (yy + .5 - ya) * (yb - ya)) / n, 0, 1)
            u, s = xx + .5 - xa - t * (xb - xa), yy + .5 - ya - t * (yb - ya)
            away |= (np.hypot(u, s) < 1.7) | (np.hypot(u + .5, s - 1.3) < 1.4) & (v.max(2) < 40)
    clean = a.astype(float)
    known = ~away
    clean = spread(clean * known[..., None], known)
    alpha = clean[..., 3]
    # Rock is what covers the ground completely; everything thinner is shadow.
    rock = alpha > 215
    colour = spread(clean[..., :3] * rock[..., None], rock)
    level = colour @ GREY
    near = windows(rock.astype(float), 1).max(-1) > 0
    fine = detail(level, near)
    big = up(level)
    for _ in range(4):
        shown = big + fine
        fine += np.repeat(np.repeat(level - down(shown), 4, 0), 4, 1) * .5
        fine = np.where(np.abs(fine) > 70, np.sign(fine) * 70, fine)
    ratio = np.clip((big + fine) / np.maximum(big, 6), .25, 2.2)
    rgb = np.clip(up(colour) * ratio[..., None], 0, 255)
    # The edge of the rock follows its own cracks a little.
    edge = smooth(np.kron(rock, np.ones((4, 4))).astype(float), 2.1) + np.clip(fine, -30, 30) * .004
    solid = edge > .5
    thin = np.where(rock, 0, alpha)
    thin = spread(thin[..., None], ~rock)[..., 0]
    hard = (alpha > 60) & (np.abs(windows(alpha, 1) - alpha[..., None]).max(-1) > 90) & ~rock & (windows(rock.astype(float), 1).sum(-1) < 3)
    soft = np.clip(up(spread(thin[..., None], ~hard)[..., 0]), 0, 255)
    shade = np.clip(up(spread(clean[..., :3] * (~rock & (alpha > 0))[..., None], ~rock & (alpha > 0))), 0, 255)
    # Roots and foam have hard borders.
    crisp = smooth(np.kron(np.where(hard, 1., 0.), np.ones((4, 4))), 1.6)
    tone = up(spread(np.where(hard, alpha, 0)[..., None], hard)[..., 0]) if hard.any() else soft
    soft = np.where(crisp > .42, np.maximum(tone, soft), soft)
    out_rgb, out_a = np.where(solid[..., None], rgb, shade), np.where(solid, 255, soft)
    for path in paths:
        pipe(out_rgb, out_a, path)
    lot = (ground != (0, 0, 255)).any(2)
    out_a = np.where(lot, out_a, np.where(out_a > 140, 255, 0))
    for x, y, tones in posts:
        n = len(tones) * 4
        run = np.interp((np.arange(n) + .5) / 4, np.arange(len(tones)) + .5, tones)
        for k, f in ((0, .72), (1, 1.04), (2, .9)):
            out_rgb[y * 4:y * 4 + n, x * 4 + k] = np.clip(run * f, 0, 252)[:, None]
            out_a[y * 4:y * 4 + n, x * 4 + k] = 255
        out_rgb[y * 4, x * 4:x * 4 + 3] = 244
        out_a[y * 4 + n:y * 4 + n + 1, x * 4:x * 4 + 3] = 200
        out_rgb[y * 4 + n:y * 4 + n + 1, x * 4:x * 4 + 3] = 20
    return np.dstack([np.clip(out_rgb, 0, 255), np.clip(out_a, 0, 255)]).round().astype(np.uint8)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mines", nargs="*")
    parser.add_argument("--look", help="a picture of the first cell, 1x above ours")
    args = parser.parse_args()
    for mine in args.mines or MINES:
        enlarge(mine, args.look)
        print(mine)
