#!/usr/bin/env python3
"""Writes the 4x ground sheets (`*_base_shape.png`) of the town buildings. Run `make_houses.py` first: ground is only black
where a building hides it. Without a sheet, all of them; --look OUT.png draws a board, 1x left and ours right."""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "slop/tools"), str(ROOT / "slop/models")]
import groundkit  # noqa: E402
import housekit  # noqa: E402
import shapekit  # noqa: E402
import yards  # noqa: E402

SHEETS = {"temperate": ("officeblocks", "tallofficeblock", "modernoffice", "2x2_mallandstadia", "hqs"),
          "arctic": ("1x2_tallofficeblock", "2x1_hotel", "church", "houses", "largehouses", "shopsandoffices", "tallofficeblock", "hqs"),
          "tropical": ("1x2_tallofficeblock", "churches", "flats", "houses", "shantyhouses", "tallofficeblock", "hqs"),
          "i-temperate": ("farm", "ironoremine", "oilwells", "steelmill"),
          "i-arctic": ("bank", "farm", "foodprocessingplant", "goldmine", "oilwells", "papermill", "printingworks"),
          "i-tropical": ("diamondmine", "lumbermill", "oilwells")}
LOOSE = {"farm:2": (82, 107, 3), "farm:3": (82, 107, 3), "ironoremine:0": (82, 107, 3), "goldmine:0": (82, 107, 3), "foodprocessingplant:2": (1, 8, 107)}


def lots(sheet, w, part, industry):
    """Front corner, depth (p) and width (q) of the lot."""
    if industry and w == 96:  # the one that fits
        solid = groundkit.codes(part) != 0
        return max(((32, 32, 64), (64, 64, 32)), key=lambda v: (groundkit.lot(w, len(part), v[:1], *v[1:]) == solid).sum())
    if w > 128:
        return w // 2, w // 2, w // 2
    if w == 128:
        return 64, 64, 64
    if w == 96:
        return (32, 32, 64) if sheet.startswith("1x2") else (64, 64, 32)
    return w // 2, 32, 32


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sheets", nargs="*")
    parser.add_argument("--look")
    parser.add_argument("--zoom", type=int, default=1)
    args = parser.parse_args()
    boards = []
    for name in args.sheets or [f"{c}/{s}" for c, sheets in SHEETS.items() for s in sheets]:
        climate, sheet = name.split("/")
        industry = climate.startswith("i-")
        folder = ROOT / "graphics" / ("industries" if industry else "towns") / climate.removeprefix("i-")
        home = ROOT / "graphics/towns/temperate" if sheet == "hqs" else folder
        source = folder / f"64/{sheet}_base_shape.png"
        small = np.asarray(Image.open(source).convert("RGB"))
        houses = [home / f"{z}/{sheet}_shape.png" for z in (64, 256)]
        houses = [(np.asarray(Image.open(f).convert("RGB")) != shapekit.RGB[0]).any(2) if f.exists() else None for f in houses]
        cells = {}
        for r, row in enumerate(housekit.layout(source)):
            for k, (x, y, w, h) in enumerate(row):
                part = small[y:y + h, x:x + w]
                if not groundkit.codes(part).any():
                    continue
                corner, deep, wide = lots(sheet, w, part, industry)
                partial = sheet in ("papermill", "steelmill")
                g = groundkit.Ground(part, (corner, h), deep, wide, partial)
                open_ = -1
                if houses[1] is not None:
                    open_ = g.hide_black(houses[0][y:y + h, x:x + w], houses[1][y * 4:y * 4 + h * 4 + 3, x * 4:(x + w) * 4])
                if industry:
                    g.rough(LOOSE.get(f"{sheet}:{k}", (82, 107)), (58, 40, 106, 80) if name == "i-temperate/steelmill" and k == 1 and not r else None)
                spot = yards.SPOTS.get((name, k))
                if spot:
                    spot(g, r)
                else:
                    g.pickets()
                g.greenery()
                g.house.code[g.house.code == groundkit.NONE] = 0
                cells[x, y] = g.house
                print(f"{name} {k} stage {r}: outline {g.agree:.3f}, black opened {open_}")
                if args.look:
                    big = shapekit.rgb(g.house.code)
                    big = np.where(g.house.over[..., 3:] > 0, g.house.over[..., :3], big)
                    if houses[1] is not None:
                        b = Image.open(home / f"256/{sheet}_shape.png").convert("RGB")
                        b = np.asarray(b)[y * 4:y * 4 + h * 4, x * 4:(x + w) * 4]
                        dim = np.pad((b != shapekit.RGB[0]).any(2), ((0, 3), (0, 0)))
                        big = np.concatenate([big, np.where(dim[..., None], np.pad(b, ((0, 3), (0, 0), (0, 0))), big)], 1)
                    a = np.concatenate([np.pad(np.kron(part, np.ones((4, 4, 1), np.uint8)), ((0, 3), (0, 0), (0, 0))), big], 1)
                    boards.append(a[-min(a.shape[0], (deep + wide) * 2 + 50):])
        if not args.look:
            (folder / "256").mkdir(exist_ok=True)
            image = shapekit.sheet(source, cells)
            image.save(folder / f"256/{sheet}_base_shape.png")
            if any(c.over.any() for c in cells.values()):
                paint = np.zeros((image.height, image.width, 4), np.uint8)
                for (x, y), c in cells.items():
                    paint[y * 4:y * 4 + c.h, x * 4:x * 4 + c.w] = c.over
                Image.fromarray(paint).save(folder / f"256/{sheet}_base_overlaynormal.png")
                # Trampled, lighter grass beside the lines, as in upstream's own overlay.
                near = sum(np.roll(paint[..., 3] > 0, (a, b), (0, 1)) for a in (-1, 0, 1) for b in (-2, -1, 0, 1, 2)) > 0
                paint[near] = (200, 218, 186, 255)
                Image.fromarray(paint).save(folder / f"256/{sheet}_base_overlayshading.png")
    if args.look:
        w, h = max(b.shape[1] for b in boards) + 6, max(b.shape[0] for b in boards) + 6
        cols = min(max(1, 1700 // (w * args.zoom)), len(boards))
        out = Image.new("RGB", (cols * w, -(-len(boards) // cols) * h), "white")
        for i, b in enumerate(boards):
            out.paste(Image.fromarray(b), (i % cols * w, i // cols * h))
        out.resize((out.width * args.zoom, out.height * args.zoom), 0).save(args.look)


if __name__ == "__main__":
    main()
