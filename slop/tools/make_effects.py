#!/usr/bin/env python3
"""Smoke, steam and sparks at 4x.

Loose pixels (`enlarge`): a spark becomes a thin crooked line through the pixels that touch each other, a puff
of smoke a round one; every colour stays on its spot.
Clouds (`cloud`) follow the explosions, which upstream drew at both zooms: a smooth outline, inside it a mottled pattern in clumps,
made of the colours of the 1x ramp around the shade of that place.
"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom

FOLDER = Path(__file__).resolve().parents[2] / "graphics/effects"


def enlarge(name, radius, bridge):
    a = np.asarray(Image.open(FOLDER / f"64/{name}_32bpp.png").convert("RGB")).astype(int)
    h, w = a.shape[:2]
    white = (a >= 254).all(2)
    drawn = ~white & ~((a[..., :2] == 0).all(2) & (a[..., 2] >= 254))
    out = np.kron(np.where(white[..., None], a, (0, 0, 255)), np.ones((4, 4, 1), int))
    y, x = np.mgrid[:h * 4, :w * 4] + .5
    best = np.full(out.shape[:2], 9.)
    for j, i in np.argwhere(drawn):
        cy, cx = j * 4 + 2, i * 4 + 2
        box = np.s_[max(cy - 10, 0):cy + 10, max(cx - 10, 0):cx + 10]
        shapes = [np.hypot(y[box] - cy, x[box] - cx) / radius]
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if (dy or dx) and drawn[j + dy, i + dx] and bridge:
                    t = np.clip(((y[box] - cy) * dy + (x[box] - cx) * dx) / (dy * dy + dx * dx) / 4, 0, .5)
                    shapes.append(np.hypot(y[box] - cy - t * dy * 4, x[box] - cx - t * dx * 4) / bridge)
        d = np.minimum.reduce(shapes)
        ok = (d < 1) & (d < best[box]) & (out[box] != 255).any(2)
        out[box][ok] = a[j, i]
        best[box] = np.where(ok, d, best[box])
    # The frame between the cells stays.
    frame = np.kron(white, np.ones((4, 4), bool))
    out[frame] = 255
    Image.fromarray(np.uint8(out)).save(FOLDER / f"256/{name}_32bpp.png")


def cloud(name, soft=.75, cut=.5, mottle=1., loose=()):
    """loose: cells that are nothing but single pixels."""
    if loose:
        enlarge(name, 2.2, 1.8)
        dots = np.asarray(Image.open(FOLDER / f"256/{name}_32bpp.png"))
    a = np.asarray(Image.open(FOLDER / f"64/{name}_32bpp.png").convert("RGB")).astype(int)
    size = a.shape[0] - 2
    rng = np.random.default_rng(1)
    out = np.full((a.shape[0] * 4, a.shape[1] * 4, 3), 255)
    for x0 in range(1, a.shape[1] - size, size + 1):
        cell = a[1:1 + size, x0:x0 + size]
        drawn = ~((cell[..., :2] == 0).all(2) & (cell[..., 2] >= 254))
        shades, count = np.unique(cell[drawn], axis=0, return_counts=True)
        ramp = np.array(sorted(shades[count > .05 * drawn.sum()].tolist(), key=sum))
        level = np.argmin(np.abs(cell[:, :, None] - ramp).sum(3), 2).astype(float)
        weight = gaussian_filter(drawn.astype(float), .8)
        level = np.where(drawn, level, gaussian_filter(level * drawn, .8) / np.maximum(weight, 1e-3))

        def up(f, s):
            big = zoom(np.pad(f, 3, mode="edge"), 4, order=1, grid_mode=True, mode="nearest")
            return gaussian_filter(big, s * 4)[12:-12, 12:-12]
        inside = up(drawn.astype(float), soft * .8) > cut
        noise = sum(k * gaussian_filter(rng.standard_normal(inside.shape), s) * s * 3.5 for s, k in ((1., .45), (3., .55)))
        shade = np.rint(up(level, soft * .5) + noise * mottle * len(ramp) / 9).astype(int)
        big = np.where(inside[..., None], ramp[np.clip(shade, 0, len(ramp) - 1)], (0, 0, 255))
        place = np.s_[4:4 + size * 4, x0 * 4:(x0 + size) * 4]
        out[place] = dots[place] if x0 // (size + 1) in loose else big
    Image.fromarray(np.uint8(out)).save(FOLDER / f"256/{name}_32bpp.png")


enlarge("industries_powerstation_sparks", 1.7, 1.1)
enlarge("industries_copperoremine_smoke", 2.3, 2.1)
enlarge("vehicle_running_smoke", 2.2, 2.)
enlarge("vehicle_running_sparks", 1.7, 1.4)
cloud("industries_powerstation_smoke", .6, .47, 1.6)
cloud("vehicle_breakdownsmoke", .6, .5, 1.3)
cloud("vehicle_running_steam", .55, .42, loose=[4])
