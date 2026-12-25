#!/usr/bin/env python3
"""Review boards for one lorry row: the 1x enlarged, ours at 4x, and upstream's first generation at 4x.

Usage: python slop/tools/board.py ROW OUT_PREFIX [OLD_SHEET_4X]
Writes OUT_PREFIX-a.png and -b.png (4 views each) and OUT_PREFIX-cab.png, the cabs alone, enlarged 7 times.
With an older version of our sheet, the cab board shows it too, above the new one.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from spritekit import CELLS  # noqa: E402

V = Path(__file__).resolve().parents[2] / "graphics/vehicles"
NAME = "road_lorries_%sgeneration_32bpp.png"
CABS = {0: (0, 2, 8, 9), 1: (10, 2, 22, 16), 2: (22, 2, 31, 15), 3: (10, 6, 22, 19),
        4: (0, 11, 8, 23), 5: (0, 6, 12, 19), 6: (0, 2, 9, 15), 7: (0, 2, 12, 16)}
GRASS = (84, 128, 66)
row, prefix = int(sys.argv[1]), sys.argv[2]
try:
    font = ImageFont.truetype("segoeui.ttf", 20)
except OSError:
    font = ImageFont.load_default()


def cut(sheet, view, zoom, scale, box=None):
    x, w, h = CELLS[view]
    a, b, c, d = box or (0, 0, w, h)
    y = 1 + row * 24
    im = sheet.crop(((x + a) * zoom, (y + b) * zoom, (x + c) * zoom, (y + d) * zoom))
    im = im.resize((im.width * scale, im.height * scale), 0)
    return im, Image.fromarray(((np.asarray(im) != [0, 0, 255]).any(2) * 255).astype(np.uint8))


def board(rows, views, scale, boxes, out):
    size = [boxes.get(v, (0, 0, *CELLS[v][1:])) for v in views]
    tall = max(b[3] - b[1] for b in size) * scale
    im = Image.new("RGB", (20 + sum((b[2] - b[0]) * scale + 36 for b in size), len(rows) * (tall + 40)), GRASS)
    draw = ImageDraw.Draw(im)
    for r, (label, sheet, zoom) in enumerate(rows):
        draw.text((20, r * (tall + 40) + 4), label, (255, 255, 255), font)
        x = 20
        for v, b in zip(views, size):
            piece, mask = cut(sheet, v, zoom, scale // zoom, b)
            im.paste(piece, (x, r * (tall + 40) + 36 + tall - piece.height), mask)
            x += piece.width + 36
    im.save(out)


def load(path):
    return Image.open(path).convert("RGB")


one = ("1x d'origine, agrandi", load(V / "64" / (NAME % "second")), 1)
ours = ("Notre 4x (2e génération)", load(V / "256" / (NAME % "second")), 4)
theirs = ("4x de Zephyris (1re génération)", load(V / "256" / (NAME % "first")), 4)
board([one, ours, theirs], (0, 1, 2, 3), 16, {}, prefix + "-a.png")
board([one, ours, theirs], (4, 5, 6, 7), 16, {}, prefix + "-b.png")
old = [("Notre 4x, avant", load(sys.argv[3]), 4)] if len(sys.argv) > 3 else []
board(old + [("Notre 4x, maintenant" if old else ours[0], *ours[1:]), theirs], (3, 4, 5, 1, 2), 28, CABS, prefix + "-cab.png")
