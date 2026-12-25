#!/usr/bin/env python3
"""Writes the 4x sources of the town buildings and industries that upstream has not drawn.

Without a sheet, all of them. Towns are CLIMATE/SHEET, industries i-CLIMATE/SHEET.
"""
import argparse
import importlib
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "slop/tools"), str(ROOT / "slop/models")]
import housekit  # noqa: E402
import shapekit  # noqa: E402

SHEETS = {"temperate": ("officeblocks", "tallofficeblock", "modernoffice", "statues", "2x2_mallandstadia", "hqs"),
          "arctic": ("1x2_tallofficeblock", "2x1_hotel", "church", "houses", "largehouses", "largeofficeblock", "shopsandoffices", "tallofficeblock"),
          "tropical": ("1x2_tallofficeblock", "churches", "flats", "houses", "shantyhouses", "tallofficeblock"),
          "i-temperate": ("powerstation", "sawmill", "oil_refinery", "oilrig", "farm", "ironoremine", "oilwells", "steelmill"),
          "i-arctic": ("farm", "bank", "goldmine", "goldminewinch", "foodprocessingplant", "papermill", "printingworks"),
          "i-tropical": ("copperoremine", "diamondmine", "lumbermill", "waterprocessingplant", "watertower")}


def paths(name):
    climate, sheet = name.split("/")
    folder = ROOT / "graphics" / ("industries" if climate.startswith("i-") else "towns") / climate.removeprefix("i-")
    return folder / f"64/{sheet}_shape.png", folder / f"256/{sheet}_shape.png"


def models(name):
    climate, sheet = name.split("/")
    m = importlib.import_module("industries_" + climate[2:] if climate.startswith("i-") else "houses_" + climate)
    return getattr(m, ("N_" if sheet[0].isdigit() else "") + sheet.upper())


def score(small, big):
    """Silhouette overlap and share of equal colours, seen at 1x."""
    h, w = small.shape[:2]
    blocks = big[:h * 4, :w * 4].reshape(h, 4, w, 4, 3).swapaxes(1, 2).reshape(h, w, 16, 3).astype(int)
    solid = (blocks != shapekit.RGB[0]).any(3).mean(2) > .5
    want = (small != shapekit.RGB[0]).any(2)
    return (solid & want).sum() / max((solid | want).sum(), 1), np.abs(blocks.mean(2) - small)[solid & want].mean()


def enlarge_shading(a, glass):
    """Light and shade are areas with straight borders. So every 4x pixel takes the mean along that direction (2:1, 1:1 or
    upright) in which the picture agrees most: the steps of the 1x sprite become clean lines, gradients stay soft.
    glass: the windows at 1x; upstream leaves them out, but ours are not at the very same place, so these holes are filled."""
    a, holes = a.astype(float), np.zeros(glass.shape, bool)
    for _ in range(4):
        near = [np.roll(a, d, (0, 1)) for d in ((0, 1), (0, -1), (1, 0), (-1, 0))]
        count = sum(n[..., 3] > 0 for n in near)
        fill = glass & (a[..., 3] == 0) & (count >= 2)
        a[fill] = (sum(n * (n[..., 3:] > 0) for n in near) / np.maximum(count, 1)[..., None])[fill]
        holes |= fill
    a = np.kron(a, np.ones((4, 4, 1)))
    a[..., :3] *= a[..., 3:] / 255
    best, sure = None, None
    for dx, dy in ((2, 1), (2, -1), (1, 1), (1, -1), (0, 1), (1, 0)):
        mean = np.zeros(a.shape)
        for t in np.arange(-7.5, 8):
            mean += np.roll(a, (int(np.floor(t * dy / max(dx, 1) + .5)), int(np.floor(t * (dx > 0) + .5))), (0, 1)) / 16
        spread = np.minimum(mean[..., 3], 255 - mean[..., 3]) + np.abs(mean - a).sum(2) * .05
        if best is None:
            best, sure = mean, spread
        else:
            take = spread < sure
            best[take], sure[take] = mean[take], spread[take]
    alpha = best[..., 3]
    rgb = best[..., :3] * 255 / np.maximum(alpha, 1)[..., None]
    if not ((a[..., 3] > 0) & (a[..., 3] < 255)).any():
        alpha = np.where(alpha > 100, 255, 0)
    return np.dstack([np.clip(rgb, 0, 255), alpha]).astype(np.uint8), np.kron(holes, np.ones((4, 4), bool))


def overlays(source, target, cells, size, plants):
    """Final colours that a model has painted itself, and upstream's own light and shade, enlarged."""
    if plants is not None or any(c.over.any() for c in cells.values()):
        out = np.zeros((size[1], size[0], 4), np.uint8)
        for (x, y), c in cells.items():
            out[y * 4:y * 4 + c.h, x * 4:x * 4 + c.w] = c.over
        if plants is not None:
            h, w = min(size[1], len(plants)), min(size[0], plants.shape[1])
            green = plants[:h, :w, 3] > 0
            out[:h, :w][green] = plants[:h, :w][green]
        Image.fromarray(out).save(str(target).replace("_shape.png", "_overlaynormal.png"))
    shading = Path(str(source).replace("_shape.png", "_overlayshading.png"))
    if any((c.tint >= 0).any() for c in cells.values()):
        full = np.zeros((size[1], size[0], 4), np.uint8)
        for (x, y), c in cells.items():
            grey = np.maximum(c.tint, 0)[..., None]
            full[y * 4:y * 4 + c.h, x * 4:x * 4 + c.w] = np.concatenate([np.repeat(grey, 3, 2), np.where(c.tint >= 0, 255, 0)[..., None]], 2)
        Image.fromarray(full).save(str(target).replace("_shape.png", "_overlayshading.png"))
    elif shading.exists():
        def glazed(file):
            return np.isin(np.asarray(Image.open(file).convert("RGB")).astype(int) @ (65536, 256, 1), [(shapekit.RGB[k] * np.array((65536, 256, 1))).sum() for k in shapekit.MATS["glass"]])
        a = np.asarray(Image.open(shading).convert("RGBA"))
        glass = glazed(source)[:a.shape[0], :a.shape[1]]
        out, holes = enlarge_shading(a, np.pad(glass, [(0, m - n) for m, n in zip(a.shape, glass.shape)]))
        full = np.zeros((size[1], size[0], 4), np.uint8)
        full[:out.shape[0], :out.shape[1]] = out[:size[1], :size[0]]
        h, w = min(size[1], len(holes)), min(size[0], holes.shape[1])
        full[:h, :w][holes[:h, :w] & glazed(target)[:h, :w]] = 0
        Image.fromarray(full).save(str(target).replace("_shape.png", "_overlayshading.png"))


def idmap(target, cells, size):
    """The mine's wheel turns in three pictures; upstream copies what stands still from the first one, so that dithering does
    not flicker. This marks it: the largest connected part that is equal in all three."""
    first = [c for (x, y), c in sorted(cells.items()) if y == 1][:3]
    corners = [k for k in sorted(cells) if k[1] == 1][:3]
    same = first[0].code > 0
    for c in first[1:]:
        same &= (c.code == first[0].code) & (c.over == first[0].over).all(2) & (c.tint == first[0].tint)
    left, best = same.copy(), None
    while left.any():
        part = np.zeros(same.shape, bool)
        part[tuple(np.argwhere(left)[0])] = True
        while True:
            more = sum(np.roll(part, d, (0, 1)) for d in ((0, 0), (0, 1), (0, -1), (1, 0), (-1, 0))) > 0
            more &= left
            if (more == part).all():
                break
            part = more
        left &= ~part
        if best is None or part.sum() > best.sum():
            best = part
        if best.sum() >= left.sum():
            break
    out = np.zeros((size[1], size[0]), np.uint8)
    for x, y in corners:
        out[y * 4:y * 4 + best.shape[0], x * 4:x * 4 + best.shape[1]] = best
    image = Image.fromarray(out, "P")
    image.putpalette([0, 0, 255, 16, 16, 16] + [0, 0, 0] * 254)
    image.save(str(target).replace("_shape.png", "_idmap.png"))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("sheets", nargs="*", help="(i-)CLIMATE/SHEET, with --look also CLIMATE/SHEET:COLUMN,COLUMN")
    parser.add_argument("--look", help="draw a board here, 1x left and ours right, and write no sheet")
    parser.add_argument("--zoom", type=int, default=1)
    parser.add_argument("--stage", default="012")
    args = parser.parse_args()
    look, zoom, stage = args.look, args.zoom, [int(v) for v in args.stage]
    names = args.sheets or [f"{c}/{s}" for c, sheets in SHEETS.items() for s in sheets]
    boards = []
    for name in names:
        name, _, only = name.partition(":")
        source, target = paths(name)
        small = np.asarray(Image.open(source).convert("RGB"))
        cells = {}
        # Palms and bushes, cut out of upstream's 4x trees by cut_plants.py.
        plants = ROOT / f"slop/models/plants/{name.split('/')[1]}.png"
        plants = np.asarray(Image.open(plants)) if name.startswith("tropical/") and plants.exists() else None
        for r, row in enumerate(housekit.layout(source)):
            for k, ((x, y, w, h), make) in enumerate(zip(row, models(name))):
                if make is None or only and str(k) not in only.split(",") or r not in stage:
                    continue
                c = make(r)
                if c is None:
                    continue
                w = min(w, c.w // 4)  # one sheet of upstream has a stray piece beside its cells
                assert c.w == w * 4 and 0 <= c.h - h * 4 < 4, (name, k, r, c.w / 4, c.h / 4, w, h)
                cells[x, y] = c
                part, big = small[y:y + h, x:x + w], shapekit.rgb(c.result())
                iou, diff = score(part, big)
                seen = c.over[..., 3] > 0
                big = np.where(seen[..., None], c.over[..., :3], big)
                shade = np.where(c.tint >= 0, c.tint, 127.5)[..., None] / 255
                if (c.tint >= 0).any():  # about what upstream's overlay mode does at half strength
                    v = big / 255
                    big = ((v + np.where(v < .5, 2 * v * shade, 1 - 2 * (1 - v) * (1 - shade))) * 127.5).astype(np.uint8)
                if plants is not None and not r:
                    green = plants[y * 4:y * 4 + h * 4, x * 4:x * 4 + w * 4]
                    big[:len(green)] = np.where(green[..., 3:] > 0, green[..., :3], big[:len(green)])
                # Background where the 1x sprite is solid all round.
                solid = (part != shapekit.RGB[0]).any(2)
                inner = np.minimum.reduce([np.roll(solid, (a, b), (0, 1)) for a in (-1, 0, 1) for b in (-1, 0, 1)])
                gaps = int((np.kron(inner, np.ones((4, 4), bool)) & (big[:h * 4, :w * 4] == shapekit.RGB[0]).all(2)).sum())
                print(f"{name} {k} stage {r}: overlap {iou:.3f}, colour {diff:.1f}" + (f", {gaps} pixels of gaps" if gaps and not r else ""))
                if look:
                    boards.append((r, k, np.concatenate([np.kron(part, np.ones((4, 4, 1), np.uint8)), big[:h * 4]], 1)))
        if not look:
            target.parent.mkdir(exist_ok=True)
            sheet = shapekit.sheet(source, cells)
            sheet.save(target)
            overlays(source, target, cells, sheet.size, plants)
            if name == "i-tropical/copperoremine":
                idmap(target, cells, sheet.size)
    if look:
        wide = max(b[2].shape[1] for b in boards) + 6
        high = max(b[2].shape[0] for b in boards) + 6
        cols = min(max(1, 1560 // (wide * zoom)), len(boards))
        rows = -(-len(boards) // cols)
        out = Image.new("RGB", (cols * wide, rows * high), "white")
        for i, (_, _, b) in enumerate(boards):
            out.paste(Image.fromarray(b), (i % cols * wide, i // cols * high))
        out.resize((out.width * zoom, out.height * zoom), 0).save(look)


if __name__ == "__main__":
    main()
