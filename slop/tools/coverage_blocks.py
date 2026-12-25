#!/usr/bin/env python3
"""Name every block without 4x sprites, outside Toyland, the interface and empty sprites.

Same reading of the pnml files as coverage.py, one line per block.
Usage: python3 slop/tools/coverage_blocks.py [WORD...]   only files whose name holds one of the words
"""
import glob, os, re, sys

from coverage import ROOT, block, count, load, templates

SKIP = "gui|cursor|toyland|faces|logos|flags|preview"


def main():
    paths = sorted(glob.glob(ROOT + "/baseset/nml/**/*.pnml", recursive=True))
    everywhere = {}
    for p in glob.glob(ROOT + "/templates/*.pnml") + paths:
        everywhere.update(templates(load(p)))
    for path in paths:
        name = os.path.relpath(path, ROOT).replace(os.sep, "/")
        words = sys.argv[1:]
        if not any(w in name for w in words) if words else re.search(SKIP, name):
            continue
        text, blocks = load(path), {}
        for m in re.finditer(r"\b(base_graphics|replacenew|replace|spriteset|alternative_sprites)\b\s*(\w*)\s*\(([^{;]*?)\)\s*\{", text):
            body, first = block(text, m.end() - 1), m[3].split(",")[0].strip()
            if m[1] == "alternative_sprites":
                if "IN_4X" in m[3] and first in blocks:
                    blocks[first][2] = True
                continue
            images = re.findall(r'"([^"]+\.png)"', m[3] + body)
            blocks[m[2] or first] = [count(body, templates(text), everywhere), images, False]
        for key, (n, images, done) in blocks.items():
            if n and not done:
                print(f"{name.split('/')[-1]:44}{key:28}{n:4}  {', '.join(sorted({os.path.basename(i) for i in images})) or 'empty'}")


if __name__ == "__main__":
    main()
