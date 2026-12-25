#!/usr/bin/env python3
"""The big picture of the README: a choice of our sprites, original 1x on the left, our 4x on the right.

Usage: python3 slop/release/poster.py [BUILD_DIR]
A sprite that the OpenGFX2 team has drawn in the meantime leaves the poster by itself.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import gallery
from spritelist import ROOT, Block, everything

# file (part of the name), block, numbers of the sprites in the block
CHOICE = [line.split() for line in (Path(__file__).parent / "poster.txt").read_text().splitlines() if line and line[0] != "#"]
COLUMNS, GAP, GROUND, DARK, INK = 4, 14, (92, 132, 72), (34, 42, 34), (236, 240, 230)


def row(some):
    """Sprites next to each other on grass, standing on one line."""
    h = max(a.shape[0] for a in some) + 2 * GAP
    out = np.empty((h, sum(a.shape[1] + GAP for a in some) + GAP, 3), np.uint8)
    out[:] = GROUND
    x = GAP
    for a in some:
        out[h - GAP - a.shape[0]:h - GAP, x:x + a.shape[1]] = gallery.on_ground(a)
        x += a.shape[1] + GAP
    return out


def main():
    if len(sys.argv) > 1:
        gallery.BUILD = Path(sys.argv[1])
    ours = {(b.file, b.name): b for b, who in everything() if who == "slop"}
    cards = []
    for file, name, numbers in CHOICE:
        block = next((b for (f, n), b in ours.items() if n == name and file in f), None)
        if not block:
            print("not ours (any more):", file, name)
            continue
        found = []
        for number in map(int, numbers.split(",")):
            one = Block(block.file, block.name, 0, "", [block.small()[number]], {k: ([v[0][number]], v[1]) for k, v in block.alt.items() if len(v[0]) > number})
            found += list(gallery.pairs(one))
        if found:
            cards.append(np.hstack([row([p[side] for p in found]) for side in (0, 1)]))
    # columns filled from the shortest one, every card centred in its column
    width = max(c.shape[1] for c in cards)
    columns = [[] for _ in range(COLUMNS)]
    for c in sorted(cards, key=lambda c: -c.shape[0]):
        min(columns, key=lambda col: sum(x.shape[0] + 6 for x in col)).append(c)
    height, head = max(sum(c.shape[0] + 6 for c in col) for col in columns), 92
    out = Image.new("RGB", (COLUMNS * (width + 6) + 6, height + head), DARK)
    draw = ImageDraw.Draw(out)
    big, small = ImageFont.load_default(38), ImageFont.load_default(24)
    draw.text((18, 6), "SLOPenGFX 2 High Res", INK, big)
    draw.text((18, 54), "In every pair: original 1x sprite of OpenGFX2 on the left (enlarged), AI-made 4x filler on the right", INK, small)
    for i, col in enumerate(columns):
        spare = height - sum(c.shape[0] + 6 for c in col)
        y = head
        for j, c in enumerate(col):
            h = c.shape[0] + spare // len(col) + (spare % len(col) if j == len(col) - 1 else 0)
            x = 6 + i * (width + 6)
            draw.rectangle((x, y, x + width - 1, y + h - 1), GROUND)
            out.paste(Image.fromarray(c), (x + (width - c.shape[1]) // 2, y + (h - c.shape[0]) // 2))
            y += h + 6
    path = gallery.webp(ROOT / "slop/gallery/poster.webp", np.asarray(out))
    print(path, out.size, f"{path.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
