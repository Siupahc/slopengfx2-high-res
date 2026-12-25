#!/usr/bin/env python3
"""Second generation lorries at 4x: upstream's own 4x bodies, new cab, new rear mudguards.

Usage: python slop/tools/make_lorries_second.py [--fit] [--preview DIR]
Writes graphics/vehicles/256/road_lorries_secondgeneration_32bpp.png. Only the rows in ROWS are drawn, the
other cells stay empty and must not get an alternative_sprites line.

--fit prints cab projections fitted to the 1x silhouettes, to paste into CAB_FIT.
"""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "slop/tools"), str(ROOT / "slop/models")]
from spritekit import CELLS, RAMPS, RAMP_IDS, blur, ramp_values, render, stroke_field, view_matrix  # noqa: E402
import road_lorries as lorries  # noqa: E402

V = ROOT / "graphics/vehicles"
OUT = V / "256/road_lorries_secondgeneration_32bpp.png"
ROWS = {0: "coal"}
# Rows that share the cab but not the body: pixels equal in most of them belong to the cab.
TWINS = (0, 1, 2, 4, 5, 10)
# Steps lighter, so that the cab is on average as light as at 1x.
LIFT = {0: .4, 1: .4, 2: .25, 3: .45, 4: .2, 5: .8, 6: .25, 7: .25}
AWAY = (0, 1, 7)  # views where the body hides part of the cab

CAB_FIT = {  # started from --fit, then set by hand: keep the slopes near the 2:1 lines of the body
    0: {"oy": -1.1, "ky": .08},  # flatter, so that a strip of the back wall shows
    1: {"kz": -.12, "kx": .06, "ox": -1.66, "ky": -.03, "oy": .75, "wx": -.04},
    2: {"ox": -.3, "wy": -.08},
    3: {"kz": -.15, "kx": .05, "ox": -1.35, "ky": .025, "oy": -.6},
    4: {"oy": .8},
}
CAB_FIT.update({5: CAB_FIT[3], 6: CAB_FIT[2], 7: CAB_FIT[1]})


def load(path):
    return np.asarray(Image.open(path).convert("RGB")).astype(int)


ONE_A = load(V / "64/road_lorries_firstgeneration_32bpp.png")
ONE_B = load(V / "64/road_lorries_secondgeneration_32bpp.png")
FOUR_A = load(V / "256/road_lorries_firstgeneration_32bpp.png")


def cell(sheet, row, view, z=1):
    x, w, h = CELLS[view]
    y = 1 + row * 24
    return sheet[y * z:(y + h) * z, x * z:(x + w) * z]


def filled(a):
    return ~(a == [0, 0, 255]).all(2)


def grow(seed, allowed):
    while True:
        p = np.pad(seed, 1)
        n = (p[1:-1, :-2] | p[1:-1, 2:] | p[:-2, 1:-1] | p[2:, 1:-1] | seed) & allowed | seed
        if (n == seed).all():
            return seed
        seed = n


def cab_mask(sheet, row, view, z):
    """Pixels of the cab in a sheet whose rows share the same cab."""
    a = cell(sheet, row, view, z)
    same = sum((cell(sheet, r, view, z) == a).all(2).astype(int) for r in TWINS if r != row) >= 3
    h, w = a.shape[:2]
    y, x = np.mgrid[0:h, 0:w] / z
    zone = [y < 8, (x >= 16) | (y < 9) & (x >= 11), x >= 23, x >= 10.5, y >= 12, x < 11.5, x < 8, (x < 5) | (y < 9) & (x < 11)][view]
    seed = same & filled(a) & zone
    if view in AWAY:  # its back wall shows above the body, partly different per row
        ramp, _ = ramp_values(a)
        if view:  # grey pixels up there are the box, equal by chance
            seed &= (ramp != RAMP_IDS.index("grey")) | ((x >= 16) if view == 1 else (x < 5))
        blue = np.isin(ramp, [RAMP_IDS.index("cc"), RAMP_IDS.index("glass")])
        back = [y < 8, (x >= 10.5) & (y < 9 + (x - 11) * .45), None, None, None, None, None, (x < 11.4) & (y < 8 + (11 - x) * .45)][view]
        seed = grow(seed, blue & filled(a) & back)
    return seed & filled(a)


# Upstream's front wheel is reused: centre and radii in the older sheet, and how far it moves (1x pixels).
FRONT_WHEEL = {1: (18.85, 12.1, 1.75, 2.15, 0), 2: (26.4, 13.4, 1.85, 1.8, -1), 3: (12.6, 17.0, 1.55, 2.05, 0)}
# Columns of the flat blue mudguard panel in the 1x sprites.
PANEL = {1: (9, 12), 2: (6, 11), 3: (3, 6), 5: (16, 19), 6: (20, 25), 7: (10, 13)}


def smooth_guide(one, ramp_name, z=4):
    """Shade of one ramp in a 1x cell, interpolated to 4x; other pixels count as missing."""
    ramp, value = ramp_values(one)
    ok = np.kron(ramp == RAMP_IDS.index(ramp_name), np.ones((z, z))).astype(float)
    v = np.kron(value, np.ones((z, z))) * ok
    s = z * .5
    return (blur(v, s) + 1e-3 * blur(v, 4 * s)) / (blur(ok, s) + 1e-3 * blur(ok, 4 * s) + 1e-9)


def mudguards(img, blue, new1, view):
    """Repaint the rounded blue mudguards of the older lorry: one flat panel, the rest is bare metal."""
    h, w = blue.shape
    x = np.mgrid[0:h, 0:w][1] / 4
    lo, hi = PANEL[view]
    panel = blue & (x >= lo) & (x < hi)
    along = view_matrix(view)[:, 0]
    grain = .7 * stroke_field(h, w, along, 5)
    around = np.pad(panel, 1)
    edge = panel & ~(around[1:-1, :-2] & around[1:-1, 2:])
    for where, name, top in ((panel, "cc", 7), (blue & ~panel, "grey", 6)):
        v = smooth_guide(new1, name) + grain - (edge * .9 if name == "cc" else 0)
        table = np.array(RAMPS[name])
        img[where] = table[np.clip(np.rint(v), 0, top).astype(int)][where]


def extrude(img, gap, body, view):
    """The box looks the same along its length: continue it along the 2:1 lines behind the cab."""
    side = 1 if view == 3 else -1
    for y, x in zip(*np.where(gap)):
        for k in range(1, 30):
            u, v = x - 2 * k * side, y - k
            if v < 0 or not 0 <= u < gap.shape[1]:
                break
            if body[v, u]:
                img[y, x] = img[v, u]
                break


def drop_specks(img, least=8):
    solid = np.pad(filled(img), 1).astype(int)
    near = solid[1:-1, :-2] + solid[1:-1, 2:] + solid[:-2, 1:-1] + solid[2:, 1:-1]
    spike = filled(img) & (near <= 1)
    spike[24:] = False  # only on top of the roof
    img[spike] = (0, 0, 255)
    left = filled(img)
    while left.any():
        seed = np.zeros_like(left)
        seed[tuple(np.argwhere(left)[0])] = True
        part = grow(seed, left)
        if part.sum() < least:
            img[part] = (0, 0, 255)
        left = left & ~part


def cab_layer(view, fit, wheels=True, **kw):
    # Fits are stored for views 1-3; for their mirror images only the shift changes sign.
    if view > 4 and "ox" in fit:
        fit = dict(fit, ox=-fit["ox"])
    if view > 4:
        fit = {k: -v if k in ("kx", "wy") else v for k, v in fit.items()}
    return render(lorries.cab_second(view, wheels), view, matrix=view_matrix(view, 27.6, **fit), **kw)


def draw(args):
    row, view = args
    old4, old1, new1 = cell(FOUR_A, row, view, 4), cell(ONE_A, row, view), cell(ONE_B, row, view)
    cab4 = cab_mask(FOUR_A, row, view, 4)
    cab1 = cab_mask(ONE_B, row, view, 1)
    body = filled(old4) & ~cab4
    # Model of the body: only for what the older cab used to hide.
    model, in_model = render(lorries.second_body(ROWS[row], view), view, seed=3, guide=np.where(cab1[..., None], [0, 0, 255], new1))
    img = np.full_like(old4, 0)
    img[...] = (0, 0, 255)
    img[body] = old4[body]
    ramp, _ = ramp_values(old4)
    if view in PANEL:
        mudguards(img, body & (ramp == RAMP_IDS.index("cc")), new1, view)
    if view in (3, 5):
        extrude(img, cab4 & in_model, body, view)
    if view == 4:  # the front rim of the box, one row of it shows now
        gap = cab4 & in_model
        img[gap] = np.where((model > 216) & (model[..., :1] == model[..., 2:]), 216, model)[gap]
    guide = np.where(cab1[..., None], new1, [0, 0, 255])
    cab, in_cab = cab_layer(view, CAB_FIT[view], view in (0, 4), seed=20 + min(view, 8 - view), guide=guide, follow=.55, lift=LIFT[view])
    top = in_cab & ~body if view in AWAY else in_cab
    img[top] = cab[top]
    if view not in (0, 4):
        h, w = body.shape
        y, x = (np.mgrid[0:h, 0:w] + .5) / 4
        cx, cy, rx, ry, move = FRONT_WHEEL[min(view, 8 - view)]
        if view > 4:
            cx, move = CELLS[view][1] - cx, -move
        wheel = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1
        wheel &= filled(old4) & (ramp == RAMP_IDS.index("grey"))
        img[np.roll(wheel, move * 4, 1)] = old4[wheel]
    drop_specks(img)
    return img.astype(np.uint8)


def fit_view(view):
    want = cab_mask(ONE_B, 0, view, 1)
    body1 = filled(cell(ONE_B, 0, view)) & ~want

    def f(o):
        m = cab_layer(view, o, zoom=2, ss=1)[1]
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


if __name__ == "__main__":
    with Pool(12) as pool:
        if "--fit" in sys.argv:
            for view, a, b, o in pool.imap(fit_view, range(5)):
                print(f"    {view}: {o},  # {a:.3f} -> {b:.3f}")
            sys.exit()
        jobs = [(r, v) for r in ROWS for v in range(8)]
        cells = pool.map(draw, jobs, 1)
    # Empty cells keep the frame of the older sheet: blue cells on white.
    # Rebuilt from the 1x sheet, whose layout is the same at every zoom.
    sheet = np.kron(np.where((ONE_B == [255, 255, 255]).all(2)[..., None], 255, [0, 0, 255]), np.ones((4, 4, 1))).astype(np.uint8)
    for r in range(sheet.shape[0] // 96):
        for c in range(3):
            for x, w, h in CELLS:
                sheet[(1 + r * 24) * 4:(1 + r * 24 + h) * 4, (x + c * 174) * 4:(x + c * 174 + w) * 4] = (0, 0, 255)
    for (r, v), img in zip(jobs, cells):
        x, w, h = CELLS[v]
        sheet[(1 + r * 24) * 4:(1 + r * 24 + h) * 4, x * 4:(x + w) * 4] = img
    allowed = {c for table in RAMPS.values() for c in table} | {(0, 0, 255), (255, 255, 255)}
    print("colours outside upstream's palette:", len({tuple(c) for c in np.unique(sheet.reshape(-1, 3), axis=0)} - allowed))
    Image.fromarray(sheet).save(OUT)
    if "--preview" in sys.argv:
        d = Path(sys.argv[sys.argv.index("--preview") + 1])
        for r in ROWS:
            y0, y1 = r * 24, r * 24 + 24
            strips = [np.kron(ONE_B[y0:y1, :175], np.ones((4, 4, 1))), sheet[y0 * 4:y1 * 4, :700], FOUR_A[y0 * 4:y1 * 4, :700]]
            for name, (a, b) in {"left": (0, 260), "mid": (260, 480), "right": (476, 700)}.items():
                im = np.vstack([s[:, a:b] for s in strips]).astype(np.uint8)
                Image.fromarray(im).resize((im.shape[1] * 5, im.shape[0] * 5), 0).save(d / f"gen2_{ROWS[r]}_{name}.png")
