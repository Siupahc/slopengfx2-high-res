#!/usr/bin/env python3
"""Finds 4x sprites of ours whose cell takes in rows or columns of the white frame: they show as white lines in the game.

Usage: check_frames.py BUILD_DIR, after a build (WSL). Reads every `#ez` line, works its templates out and looks at the
finished 8bpp images, of upstream too: tiled sheets have another layout than their sources.
"""
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(sys.argv[1])
Image.MAX_IMAGE_PIXELS = None


def parts(text):
    """Calls and [boxes] of a template body."""
    text = re.sub(r"//[^\n]*", "", text)
    for m in re.finditer(r"(\w+)\s*\(((?:[^()]|\([^()]*\))*)\)|\[([^\]]*)\]", text):
        yield (m[1], split(m[2])) if m[1] else (None, split(m[3]))


def split(text):
    out, depth, word = [], 0, ""
    for ch in text:
        depth += (ch == "(") - (ch == ")")
        if ch == "," and not depth:
            out.append(word.strip())
            word = ""
        else:
            word += ch
    return [*out, word.strip()] if word.strip() else out


def boxes(name, args, known):
    if name not in known:
        return
    names, body = known[name]
    env = dict(zip(names, args))
    for call, inner in parts(body):
        try:
            values = [eval(v.replace("/", "//"), {}, env) if call or k < 4 else 0 for k, v in enumerate(inner)]
        except Exception:
            continue
        if call:
            yield from boxes(call, values, known)
        elif len(values) >= 4:
            yield values[:4]


def main():
    text = "\n".join(p.read_text(encoding="utf8") for p in [*(ROOT / "templates").glob("*.pnml"), *(ROOT / "baseset").rglob("*.pnml")])
    known = {m[1]: (split(m[2]), m[3]) for m in re.finditer(r"template (\w+)\s*\(([^)]*)\)\s*\{(.*?)\n\}", text, re.S)}
    known |= {m[1]: (split(m[2]), m[3]) for m in re.finditer(r"template (\w+)\s*\(([^)]*)\)\s*\{([^\n}]*)\}", text)}
    pictures, seen, bad = {}, set(), 0
    for m in re.finditer(r'^#ez alternative_sprites\s*\((\w+),[^"]*"\.\./([^"]+)"\s*\)\s*\{(.*)\}', text, re.M):
        source = m[2]
        if source not in pictures:
            pictures[source] = (np.asarray(Image.open(ROOT / source).convert("RGB")) == 255).all(2)
        white = pictures[source]
        for call, inner in parts(m[3]):
            values = [eval(v) if re.fullmatch(r"[-\d+*/ ()]+", v) else 0 for v in inner]
            for x, y, w, h in boxes(call, values, known) if call else [values[:4]]:
                cell = white[y:y + h, x:x + w]
                if not cell.size or (source, x, y) in seen:
                    continue
                seen.add((source, x, y))
                rows, columns = np.flatnonzero(cell.mean(1) > .9), np.flatnonzero(cell.mean(0) > .9)
                if len(rows) or len(columns):
                    bad += 1
                    print(f"{m[1]:8} {source[9:]:60} {x},{y} {w}x{h}: rows {rows[:4]} columns {columns[:4]}")
    print(len(seen), "cells of", len(pictures), "sheets")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
