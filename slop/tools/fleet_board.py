#!/usr/bin/env python3
"""One picture with every lorry of a generation at 4x, to review them at a glance.

Usage: python slop/tools/fleet_board.py second|third OUT.png [VIEWS] [SCALE] [LORRIES_PER_LINE]
VIEWS are digits: 0 N, 1 NE, 2 E, 3 SE, 4 S, 5 SW, 6 W, 7 NW.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_lorries as m  # noqa: E402

GRASS = (84, 128, 66)
generation, out = sys.argv[1:3]
views = [int(c) for c in (sys.argv[3] if len(sys.argv) > 3 else "321")]
scale, per = (int(a) for a in (sys.argv[4:6] if len(sys.argv) > 5 else (3, 3)))
tiles = []
for sprite in m.SPRITES:
    tall = max(m.CELLS[v][2] for v in views) * 4
    line = []
    for v in views:
        a = m.cell(256, generation, sprite, v)
        tile = np.full((tall + 4, a.shape[1] + 5, 3), GRASS)
        tile[tall - a.shape[0]:tall, 2:2 + a.shape[1]] = np.where(m.filled(a)[..., None], a, GRASS)
        line.append(tile)
    tiles.append(np.hstack(line + [np.full((tall + 4, 10, 3), GRASS)]))
tiles += [np.full_like(tiles[0], GRASS)] * (-len(tiles) % per)
board = np.vstack([np.hstack(tiles[i:i + per]) for i in range(0, len(tiles), per)]).astype(np.uint8)
Image.fromarray(board).resize((board.shape[1] * scale, board.shape[0] * scale), 0).save(out)
