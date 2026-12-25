"""Pieces of upstream's own 4x trains that our engines reuse pixel by pixel."""
from pathlib import Path
import numpy as np
from PIL import Image
from spritekit import CELLS, RAMPS, ramp_values
from pixelkit import BLANK

V = Path(__file__).resolve().parents[2] / "graphics/vehicles/256"
SHEET = np.asarray(Image.open(V / "rail_engines_temperate_32bpp.png").convert("RGB")).astype(int)
MONO = np.asarray(Image.open(V / "monolev_wagons_32bpp.png").convert("RGB")).astype(int)
A4, SH125, DASH = 1, 6, 8


def cell(row, view, sheet=SHEET):
    x, w, h = CELLS[view]
    return sheet[(1 + row * 24) * 4:(1 + row * 24 + h) * 4, x * 4:(x + w) * 4]


def filled(a):
    return ~(a == BLANK).all(-1)


def _belt(view, col):
    """First row below the window band in a column."""
    a = cell(DASH, view)[:, col]
    blue = (a[:, 2] > a[:, 0] + 70) & filled(a)
    r = int(np.argmax(blue)) + 4
    while not blue[r] or not blue[r + 3]:
        r += 1
    return r


def _build():
    out = {}
    for name, view, cols, rows, base in (("mid", 2, list(range(12, 36)) + list(range(60, 100)), 9, 3),
                                         ("light", 1, list(range(30, 48)) + list(range(56, 78)), 8, 4), ("dark", 3, list(range(8, 20)) + list(range(38, 54)), 9, 1)):
        a = cell(DASH, view)
        tex = []
        for c in cols:
            top = _belt(view, c)
            strip = [tuple(p) for p in a[top:top + rows, c]]
            tex.append([RAMPS["cc"].index(p) - base if p in RAMPS["cc"] else 0 for p in strip])
        out[name] = np.array(tex).T
    return out


TEXTURE = _build()


def reflections(view, i, j, height):
    """Light and dark patches under a belt line: column i and row j of a side that is height rows tall."""
    t = TEXTURE["light" if view in (1, 5) else "dark" if view in (3, 7) else "mid"]
    rows, cols = t.shape
    # The soft patches stay at the belt, the two darker rows at the bottom.
    k = np.where(j < rows - 3, j, np.where(j >= height - 2, rows - (height - j), rows - 4))
    v = t[np.clip(k, 0, rows - 1), i % cols]
    return np.where((j >= rows - 3) & (j < height - 2), 0, v)


def gangway(p, where):
    """The rear wall of the Dash: bellows, door and window between blue strips."""
    a = cell(DASH, p.view)
    ok = where & filled(a)
    p.raw = getattr(p, "raw", []) + [(ok, a)]


def stand(p, img, row=DASH, sheet=SHEET):
    """Put upstream's bogies and underframe below the body, and its buffers or gangways beside it.

    p.ends says what shows at the tail and at the front: "buffer", "gangway" or None.
    """
    a = cell(row, p.view, sheet)
    for ok, src in getattr(p, "raw", []):
        img[ok] = src[ok]
    ends = getattr(p, "ends", ("buffer", "buffer"))
    under = a.copy()
    under[(a[..., 2] > a[..., 0] + 40) | (a[..., 0] > a[..., 2] + 40)] = (32, 32, 32)
    under[under.min(2) > 170] = (48, 48, 48)  # lamps of the Dash
    has = p.on.any(0)
    bottom = np.where(has, p.h - 1 - p.on[::-1].argmax(0), 999)
    low = filled(a) & ~p.on & (p.py > bottom)
    img[low] = under[low]
    # Beside the body: tail on the left of the screen in views 1-3, on the right in views 5-7.
    cols = np.where(has)[0]
    for side, cond in ((0, p.px < cols[0]), (1, p.px > cols[-1])):
        kind = ends[side if p.view in (1, 2, 3) else 1 - side]
        if kind and p.view not in (0, 4):
            first = {1: 60, 2: 44, 3: 44, 5: 60, 6: 44, 7: 44}[p.view] if kind == "buffer" else 0
            if p.view in (1, 3, 5, 7):
                first = 0  # only buffers stick out there anyway
            ok = cond & filled(a) & ~p.on & (p.py >= first)
            img[ok] = under[ok]
    return img
