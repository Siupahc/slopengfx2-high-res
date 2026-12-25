#!/usr/bin/env python3
"""Draws the 4x semaphores that upstream has not: all British ones and the German ones with signs.

Upstream drew the light signals and the plain German semaphore at 4x. From these come the round mast with its collars, all
signs, and the whole German semaphore; only the British arms are drawn here, as thin boxes in space.
Usage: make_signals.py [--board OUT.png]
"""
import argparse
import sys
import types
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "graphics")]
sys.modules.setdefault("blend_modes", types.ModuleType("blend_modes"))  # upstream's module imports it; not needed here
from tools import openttd_palette, openttd_palette_animated  # noqa: E402

SIGNALS = ROOT / "graphics/signals"
W, H = 88, 120
FIXED = [i for i in range(1, 255) if i not in openttd_palette_animated]
PALETTE = np.array([[openttd_palette[c][i] for c in "rgb"] for i in FIXED])
WARNING, KEY = (255, 255, 255), (0, 0, 255)
YELLOWS = [(68, 24, 0), (96, 44, 4), (128, 68, 8), (156, 96, 16), (184, 120, 24), (212, 156, 32), (232, 184, 16), (252, 212, 0), (252, 248, 128), (252, 252, 192)]

# How a step along the arm (to the left, seen by the driver) and a step towards the driver look on the screen, for the eight
# rows of a sheet. Upstream's German semaphore gives the measures: .87 instead of .71 for the slanted views.
ARM = [(-.87, -.43), (.87, .43), (.87, -.43), (-.87, .43), (0, .5), (0, -.5), (-1, 0), (1, 0)]
FRONT = [(-.87, .43), (.87, -.43), (-.87, -.43), (.87, .43), (1, 0), (-1, 0), (0, .5), (0, -.5)]
RISE = .95
MAST = 44  # middle of the round mast in every cell


def load(name, zoom):
    im = Image.open(SIGNALS / f"{64 * zoom}/{name}_32bpp.png").convert("RGBA")
    a = np.asarray(im).astype(int).copy()
    a[(a[..., :3] == KEY).all(2)] = 0
    return a


def cell(sheet, col, row, zoom=4):
    x, y = (1 + col * 23) * zoom, (1 + row * 31) * zoom
    return sheet[y:y + 30 * zoom, x:x + 22 * zoom].copy()


def snap(a):
    """Everything onto the palette."""
    out, on = a.copy(), a[..., 3] > 0
    d = ((a[on][:, None, :3] - PALETTE[None]) ** 2).sum(2)
    out[on, :3], out[on, 3] = PALETTE[d.argmin(1)], 255
    out[~on] = 0
    return out


# --- pieces of upstream's light signals ---
def round_mast(top):
    """The mast of the light signals, continued upwards to row `top`, under a dark cap."""
    light = cell(load("path_light_base", 4), 0, 0)
    out = np.zeros((H, W, 4), int)
    out[94:, 38:50] = light[94:, 38:50]
    plain, collar = light[96, 38:50], light[91:94, 38:50]
    for y in range(top, 94):
        out[y, 38:50] = plain
    for y in range(91, top + 16, -24):
        out[y:y + 3, 38:50] = collar
    for y in range(top, top + 6):  # the shadow of the cap
        out[y, :, :3] = out[y, :, :3] * (.62 + .06 * (y - top)) // 1
    cap = [("..3443..", 64), (".345664.", 64), ("34566776", 80), ("23444554", 48)]
    for k, (line, _) in enumerate(cap):
        for x, ch in enumerate(line):
            if ch != ".":
                v = int(ch) * 16
                out[top + k, 40 + x] = (v, v, v, 255)
    return out


GREYS = [16, 32, 48, 64, 80, 100, 116, 132, 148, 168, 184, 200, 216, 232, 252]


def lighter(mast, steps):
    """The masts of the semaphores are lighter in the 1x than those of the light signals (148 and 168): up the grey ramp."""
    mast = snap(mast)
    out = mast.copy()
    for a, b in zip(GREYS, GREYS[steps:]):
        out[(mast[..., :3] == a).all(2), :3] = b
    return out


def signs(kind):
    """Upstream's signs without their mast, by how they hang: slanted down or up to the right, edge at the left or right of the
    mast, seen in full. Every one with the place (x, y) of its middle."""
    sheet, col = {"entry": ("pre_light_base", 0), "exit": ("pre_light_base", 2), "combo": ("pre_light_base", 4), "oneway": ("path_light_base", 2)}[kind]
    sheet, mast, out = load(sheet, 4), round_mast(8), {}
    for name, row in (("down", 1), ("up", 2), ("left", 4), ("right", 5), ("full", 7)):
        c = cell(sheet, col, row)
        same = (np.abs(c - mast).max(2) < 6) | (c[..., 3] == 0)
        c[same] = 0
        c[:78] = 0
        if kind == "oneway":  # the foot of the lamp housing touches it: everything above the white frame goes
            white = (c[..., :3].min(2) > 170) & (c[..., 3] > 0)
            if name in ("left", "right"):
                white[:] = white.any(1)[:, None]
            c[~np.maximum.accumulate(white, 0)] = 0
        # Only the sign itself: the connected spot with the most light pixels.
        left, best, light = c[..., 3] > 0, None, (c[..., 0] > 200) & (c[..., 1] > 150)
        while left.any():
            spot = np.zeros(left.shape, bool)
            spot[tuple(np.argwhere(left)[0])] = True
            while True:
                more = left & (spot | np.roll(spot, 1, 0) | np.roll(spot, -1, 0) | np.roll(spot, 1, 1) | np.roll(spot, -1, 1))
                if (more == spot).all():
                    break
                spot = more
            left &= ~spot
            if best is None or (spot & light).sum() > (best & light).sum():
                best = spot
        ys, xs = np.nonzero(best)
        c[~best] = 0
        piece = c[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        out[name] = piece, (xs.min() + xs.max() + 1) / 2 - MAST
    return out


def paste(cell_, piece, x, y, under=False):
    """Puts a piece with its middle at x, y (4x pixels); `under`: behind what is there."""
    h, w = piece.shape[:2]
    x, y = int(round(x - w / 2)), int(round(y - h / 2))
    part = cell_[y:y + h, x:x + w]
    piece = piece[:part.shape[0], :part.shape[1]]
    on = piece[..., 3] > 0
    if under:
        on &= part[..., 3] == 0
    part[on] = piece[on]


# --- the British arm ---
class Space:
    """A cell with flat pieces in it. The nearest one to the viewer wins at every pixel, so the order does not matter."""

    def __init__(self, row, foot=117.5):
        self.row, self.foot = row, foot
        self.rgb = np.zeros((H, W, 3), int)
        self.near = np.full((H, W), -1e9)
        self.y, self.x = np.mgrid[:H, :W] + .5

    def at(self, a, d, z):
        (ax, ay), (dx, dy) = ARM[self.row], FRONT[self.row]
        return MAST + a * ax + d * dx, self.foot + a * ay + d * dy - z * RISE

    def depth(self, a, d, z):
        return (a * ARM[self.row][1] + d * FRONT[self.row][1]) * 1.74 + z * .5

    def mast(self, image):
        on = image[..., 3] > 0
        self.rgb[on] = image[on, :3]
        self.near[on] = (3 * 1. + (self.foot - self.y) / RISE * .5)[on]

    def plane(self, origin, s, t, look):
        """look(s, t) gives colours, or -1 where there is a hole, for steps along the directions s and t in space."""
        def go(v):
            p, q = self.at(*[o + e for o, e in zip(origin, v)]), self.at(*origin)
            return p[0] - q[0], p[1] - q[1], self.depth(*[o + e for o, e in zip(origin, v)]) - self.depth(*origin)
        (x0, y0), (sx, sy, sd), (tx, ty, td) = self.at(*origin), go(s), go(t)
        det = sx * ty - sy * tx
        if abs(det) < .05:
            return
        u, v = self.x - x0, self.y - y0
        a, b = (u * ty - v * tx) / det, (v * sx - u * sy) / det
        colour = look(a, b)
        near = self.depth(*origin) + a * sd + b * td
        on = (colour[..., 0] >= 0) & (near > self.near)
        self.rgb[on], self.near[on] = colour[on], near[on]

    def slab(self, origin, along, across, deep, look, rim, a0, a1, b0, b1, notched=False):
        """A thin plate: look(a, b, front) its two faces, rim(a) the colour of its edges."""
        n = tuple(k * deep for k in (0, 1, 0))
        front = [o + k for o, k in zip(origin, n)]
        if self.row in (0, 3, 6):
            self.plane(front, along, across, lambda a, b: look(a, b, True))
        else:
            self.plane(origin, along, across, lambda a, b: look(a, b, False))

        def edge(value):
            def f(s, t):
                c = np.array(rim(np.where(np.ones(s.shape, bool), s if value is None else value, 0)))
                lo, hi = (a0, a1) if value is None else (b0, b1)
                c[(s < lo if value is None else s < lo) | (s >= hi) | (t < 0) | (t >= deep)] = -1
                return c
            return f
        for b in (b0, b1):
            self.plane([o + b * e for o, e in zip(origin, across)], along, (0, 1, 0), edge(None))
        for a in (a0, a1)[:2 - notched]:
            self.plane([o + a * e for o, e in zip(origin, along)], across, (0, 1, 0), edge(a))

    def result(self):
        out = np.zeros((H, W, 4), int)
        on = self.near > -1e8
        out[on, :3], out[on, 3] = self.rgb[on], 255
        return out


def colours(shape, value):
    return np.tile(np.array(value), (*shape, 1))


RED = {"face": (160, 0, 0), "light": (196, 0, 0), "dark": (128, 0, 0), "end": (92, 0, 0), "mark": (232, 232, 232), "mark_low": (184, 184, 184)}
YELLOW = {"face": (252, 212, 0), "light": (252, 248, 128), "dark": (232, 184, 16), "end": (184, 120, 24), "mark": (16, 16, 16), "mark_low": (32, 32, 32)}
WHITE = {"face": (232, 232, 232), "light": (252, 252, 252), "dark": (200, 200, 200), "end": (148, 148, 148), "mark": (16, 16, 16), "mark_low": (32, 32, 32)}
LAMPS = {"red": ((252, 52, 52), (252, 144, 124), (196, 0, 0)), "green": ((144, 224, 92), (208, 252, 172), (88, 156, 56)),
         "yellow": ((252, 212, 0), (252, 252, 192), (232, 184, 16))}
ROOT_END, TIP, HALF, LEVER, FALL = 3.5, 25., 4.5, 6.5, 47.


SLIDE = (-4, -4, 4, 4, 0, 0, 0, 0)  # keeps the lamp before the mast in the slanted views, as in the 1x


def arm(space, height, clear, distant):
    """One arm with its spectacle, hinged at `height`. It falls by FALL degrees when the way is free."""
    angle = np.radians(FALL if clear else 0)
    along, across = (np.cos(angle), 0, -np.sin(angle)), (np.sin(angle), 0, np.cos(angle))
    pivot = (8. + SLIDE[space.row], 4.5, height)
    paint = YELLOW if distant else RED

    def blade(a, b):
        return HALF, TIP - (3.2 - np.abs(b) / HALF * 3.2) if distant else np.full(a.shape, TIP)

    def look(a, b, front):
        half, tip = blade(a, b)
        p = paint if front else WHITE
        out = colours(a.shape, p["face"])
        low = b < -half + 2
        out[low] = p["dark"]
        edge = b > half - 1
        out[edge] = p["light"]
        if distant:
            back = tip - a
            mark = (back > 3) & (back < 6.4)
        else:
            mark = (a > TIP - 7) & (a < TIP - 3.4)
        out[mark] = p["mark"]
        out[mark & low] = p["mark_low"]
        out[(b < -half + 1) & ~mark] = p["end"]
        out[(a < (ROOT_END - 1 if front else -3)) | (a >= tip) | (np.abs(b) >= half)] = -1
        return out

    def rim(a):
        p = WHITE if space.row in (1, 2, 7) else paint
        out = colours(a.shape, p["light"] if space.row in (0, 3, 6) else p["face"])
        back = TIP - a
        mark = (back > 1.5) & (back < 5.) if distant else (back > 3.4) & (back < 7)
        out[mark] = p["mark"]
        out[a >= TIP] = p["face"]
        return out
    space.slab(pivot, along, across, 2., look, rim, ROOT_END - 1 if space.row in (0, 3, 6) else -3, TIP, -HALF, HALF, distant)

    # The spectacle: a casting round the pin and two glasses, the second one comes before the lamp when the arm falls.
    second = (-LEVER * np.cos(np.radians(FALL)), -LEVER * np.sin(np.radians(FALL)))
    glasses = ((-LEVER, 0.), second)

    def near(a, b, p, q):
        d = np.array(q) - np.array(p)
        t = np.clip(((a - p[0]) * d[0] + (b - p[1]) * d[1]) / max((d ** 2).sum(), 1e-6), 0, 1)
        return np.hypot(a - p[0] - t * d[0], b - p[1] - t * d[1])
    lit = LAMPS[("yellow" if distant else "red") if not clear else "green"]
    dull = ((96, 0, 0) if not distant else (128, 68, 8)) if clear else (32, 72, 24)
    fresh = 1 if clear else 0

    def casting(a, b, front):
        d = np.minimum.reduce([near(a, b, glasses[0], (0, 0)) + .6, near(a, b, glasses[1], (0, 0)) + .6, near(a, b, *glasses) + .1, near(a, b, (0, 0), (ROOT_END, 0)) + .4])
        out = colours(a.shape, (32, 32, 32) if front else (48, 48, 48))
        out[d > 3.1] = (16, 16, 16) if front else (32, 32, 32)
        up = b * np.cos(angle) - a * np.sin(angle)
        out[(d > 3.1) & (up > 1.5)] = (80, 80, 80)
        if front:
            out[np.hypot(a, b) < 1.1] = (116, 116, 116)
            for k, (ga, gb) in enumerate(glasses):
                r = np.hypot(a - ga, b - gb)
                if k == fresh:
                    out[r < 2.9], out[r < 2.1] = lit[2], lit[0]
                    ha, hb = np.cos(angle) * -.8 - np.sin(angle) * .8, np.sin(angle) * -.8 + np.cos(angle) * .8
                    out[np.hypot(a - ga - ha, b - gb - hb) < .9] = lit[1]
                else:
                    out[r < 2.1] = dull
        out[d >= 4.1] = -1
        return out
    space.slab((pivot[0], pivot[1] + 1, height), along, across, 1.5, casting, lambda a: colours(a.shape, (48, 48, 48)), -LEVER - 3, 4, -3.5, 3.5)
    # The lamp behind it, and its light seen from the side.
    lamp = (pivot[0] - LEVER, 0, height)
    space.slab((lamp[0], 1.5, height), (1, 0, 0), (0, 0, 1), 3., lambda a, b, f: np.where(((np.abs(a) < 3) & (np.abs(b) < 4))[..., None], colours(a.shape, (48, 48, 48)), -1),
               lambda a: colours(a.shape, (64, 64, 64)), -3, 3, -4, 4)
    space.slab((lamp[0], 5.5, height), (1, 0, 0), (0, 0, 1), 4. if space.row in (4, 5) else 1.5, lambda a, b, f: colours(a.shape, -1), lambda a: colours(a.shape, lit[0]), -2, 2, -2, 2)


def rod(space, height, side):
    """The wire that pulls the arm, down one side of the mast, as on upstream's German semaphore."""
    x, y = space.at(side, 4, height)
    x0, bottom = int(np.floor(x)), int(space.at(side, 4, 0)[1])
    for k in range(int(y), min(bottom, H)):
        v = 64 if (k // 9) % 3 else 48
        if 0 <= x0 < W and space.near[k, x0] < space.depth(side, 4, (space.foot - k) / RISE):
            space.rgb[k, x0], space.near[k, x0] = (v, v, v), 0


def british(row, clear, path):
    space = Space(row)
    space.mast(lighter(round_mast(8 if path else 36), 3))
    if path:
        arm(space, 96.5, clear, False)
        arm(space, 68.5, clear, True)
        rod(space, 90, 4.6)
    else:
        arm(space, 68.5, clear, False)
        rod(space, 62, 4.6)
    return space.result()


# --- the German semaphore with a shunting signal ---
def yellowed(rgb):
    """A lit lamp in yellow."""
    v = rgb.max(1)
    k = np.interp(v, [32, 80, 110, 150, 170, 210, 232], [0, 2, 4, 6, 7, 8, 9]).round().astype(int)
    return np.array(YELLOWS)[k]


def is_arm(c):
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    return (c[..., 3] > 0) & (r > g + 40) & (r > b + 30)


# Per row: columns of the lamp box beside the mast, a point (x, y) on the line between its two lamps, slope of that line,
# distance of the lamps.
BOX = {0: (22, 35, 24, 60, .5, 11), 1: (26, 38, 26, 50, .5, 11), 2: (28, 42, 28, 60, -.5, 11), 3: (58, 72, 66, 48, -.5, 11), 6: (56, 68, 60, 57, 0, 9), 7: (24, 36, 24, 56, 0, 9)}


def german(row, clear, path):
    base = load("base_semaphore_rightside", 4)
    c, free = cell(base, int(clear), row), cell(base, 1, row)
    if not path:
        return c
    out = c.copy()
    x, y = np.arange(W)[None].repeat(H, 0), np.arange(H)[:, None].repeat(W, 1)
    if row in BOX:
        x0, x1, mx, my, slope, step = BOX[row]
        below = (x >= x0) & (x < x1) & (y >= np.floor(my + (x - mx) * slope))
        low = free.copy()
        low[~below] = 0
        if row in (0, 3, 6):  # the third lamp is always lit
            green = (free[..., 1] > free[..., 0] + 12) & (free[..., 1] > free[..., 2] + 12) & ~below
            gy, gx = np.nonzero(green)
            low[gy + step, gx, :3] = yellowed(free[gy, gx, :3])
            low[gy + step, gx, 3] = 255
        moved = np.roll(low, step, 0)
        on = (moved[..., 3] > 0) & ~(is_arm(c) & (np.roll(is_arm(c), 1, 0) | np.roll(is_arm(c), -1, 0)) & ~((c[..., 0] > 0) & below & (np.abs(x - (24 if row == 0 else 66 if row == 3 else 62)) < 6)))
        out[on] = moved[on]
        if row not in (0, 3, 6):  # a white bar across the back
            ys, xs = np.nonzero((out[..., 3] > 0) & (x >= x0 + 1) & (x < x1 - 1))
            line = {1: 56, 2: 67, 7: 59}[row] + ((x0 + x1) / 2 - xs) * {1: .8, 2: 1.3, 7: 1.}[row]
            bar = np.abs(ys - line) < 1.8
            out[ys[bar], xs[bar], :3] = (200, 200, 200)
            low_edge = np.abs(ys - line - 1.5) < .5
            out[ys[low_edge], xs[low_edge], :3] = (148, 148, 148)
    elif row == 4:
        for k, v in enumerate((32, 252, 252, 252, 232, 48)):
            out[59 + k, 52] = out[59 + k, 53] = (v, {252: 212, 232: 184}.get(v, v), {252: 0, 232: 16}.get(v, v), 255)
        out[60, 52, :3] = (252, 248, 128)
    else:
        panel = free[62:74, 40:45]
        on = panel[..., 3] > 0
        out[73:85, 40:45][on] = panel[on]
        for k, v in enumerate((48, 252, 252, 252, 232, 48)):
            out[75 + k, 38] = out[75 + k, 39] = (v, {252: 212, 232: 184}.get(v, v), {252: 0, 232: 16}.get(v, v), 255)
        out[76, 38, :3] = (252, 248, 128)
    # The white, red and white plate on the mast.
    plate = {0: (14, 21, .5), 3: (50, 57, -.5), 6: (45, 51, 0), 4: (52, 54, 0), 5: (38, 40, 0)}.get(row)
    if plate:
        a, b, slope = plate
        top, high = {0: 66, 3: 60, 6: 68, 4: 68, 5: 84}[row], 34 if row != 5 else 26
        for px in range(a, b):
            shift = int(np.floor((px - a) * slope + (.5 if slope < 0 else 0)))
            for k in range(high):
                v = (232, 232, 232) if k < 7 or k >= high - 7 else (196, 0, 0)
                if b - a > 3 and (k == 0 or px == b - 1):
                    v = (252, 252, 252) if v[1] else (252, 52, 52)
                elif k == high - 1 or px == a and b - a > 3:
                    v = (168, 168, 168) if v[1] else (128, 0, 0)
                out[top + k + shift, px] = (*v, 255)
    return out


# --- sheets ---
KINDS = {"base": ("base_semaphore_{}", None, False), "entry": ("presignal_semaphore_{}_entry", "entry", False), "exit": ("presignal_semaphore_{}_exit", "exit", False),
         "combo": ("presignal_semaphore_{}_combo", "combo", False), "twoway": ("pbs_semaphore_{}_twoway", None, True), "oneway": ("pbs_semaphore_{}_oneway", "oneway", True)}
HANG = ["down", "down", "up", "up", None, None, "full", "full"]


def sheet(side, kind):
    name, sign, path = KINDS[kind]
    name = name.format(side)
    small, plain = load(name, 1), load(KINDS["twoway" if path else "base"][0].format(side), 1)
    out = np.zeros((31 * 8 * 4 + 4, 23 * 2 * 4 + 4, 4), int)
    pieces = signs(sign) if sign else None
    for row in range(8):
        for col in range(2):
            c = (british if side == "leftside" else german)(row, bool(col), path)
            if sign:
                # The place of the sign: where the 1x sprite differs from the one without it.
                differs = [(cell(small, k, row, 1) != cell(plain, k, row, 1)).any(2) for k in (0, 1)]
                ys, _ = np.nonzero(differs[0] & differs[1] & (np.arange(30) >= 18)[:, None])
                y = (ys.min() + ys.max() + 1) * 2
                mast = MAST if side == "leftside" else {0: 16, 1: 44, 2: 48, 3: 52, 4: 48, 5: 44, 6: 48, 7: 44}[row]
                faces_us = row in (0, 3, 6)
                over = faces_us != (sign == "oneway")  # the sign for one way hangs on the back
                if HANG[row]:
                    away = (2.5 if over else 4) + (0 if side == "leftside" else 2)  # it hangs before the mast, or behind it
                    paste(c, pieces[HANG[row]][0], mast + FRONT[row][0] * (-away if sign == "oneway" else away), y, under=not over)
                else:
                    hang = "right" if (row == 4) != (sign == "oneway") else "left"
                    piece, off = pieces[hang]
                    paste(c, piece, mast + off + (0 if side == "leftside" else np.sign(off)), y)
            y0, x0 = 4 + row * 124, 4 + col * 92
            out[y0:y0 + H, x0:x0 + W] = c
    return name, snap(out)


def write(name, a):
    rgb = np.where(a[..., 3:] > 0, a[..., :3], np.array(KEY)).astype(np.uint8)
    rgb[:4], rgb[:, :4] = WARNING, WARNING
    for r in range(1, 9):
        rgb[r * 124:r * 124 + 4] = WARNING
    for c in range(1, 3):
        rgb[:, c * 92:c * 92 + 4] = WARNING
    Image.fromarray(rgb).save(SIGNALS / f"256/{name}_32bpp.png")


def board(out, names, zoom=2):
    """1x enlarged above, 4x below, for every sheet; the eight directions side by side."""
    rows = []
    for name in names:
        for z in (1, 4):
            im = Image.open(SIGNALS / f"{64 * z}/{name}_32bpp.png").convert("RGB")
            line = Image.new("RGB", (16 * (W * zoom + 4), H * zoom + 4), "white")
            for r in range(8):
                for c in range(2):
                    part = im.crop(((1 + c * 23) * z, (1 + r * 31) * z, (23 + c * 23) * z, (31 + r * 31) * z)).resize((W * zoom, H * zoom), 0)
                    line.paste(part, ((r * 2 + c) * (W * zoom + 4), 0))
            rows.append(line)
    full = Image.new("RGB", (rows[0].width, sum(r.height for r in rows)), "white")
    y = 0
    for r in rows:
        full.paste(r, (0, y))
        y += r.height
    full.save(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--board", help="start of the names of two pictures, one per side")
    args = parser.parse_args()
    for side in ("leftside", "rightside"):
        done = []
        for kind in KINDS:
            if (side, kind) == ("rightside", "base"):
                continue  # upstream's own
            name, a = sheet(side, kind)
            write(name, a)
            done.append(name)
        if args.board:
            board(f"{args.board}_{side}.png", done)


if __name__ == "__main__":
    main()
