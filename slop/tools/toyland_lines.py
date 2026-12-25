#!/usr/bin/env python3
"""Give Toyland the 4x sprites that the build already makes for it, but that no pnml line uses.

Usage: python slop/tools/toyland_lines.py BUILD_DIR
Upstream colours stations, depots, airports and roads for Toyland from the same shapes as for the other climates. So once
a shape exists at 4x, its Toyland version does too: only the lines were missing. A sheet counts when BUILD_DIR has all of its
images. Blocks that have a 4x line already stay as they are, so this can run again at any time.
"""
import re
import sys
from pathlib import Path

ROOT, BUILD = Path(__file__).resolve().parents[2], Path(sys.argv[1])
HEAD = re.compile(r'^base_graphics\s+(\w+)\(\s*\d+\s*,\s*"\.\./([^"]*/)64/([^"]*?)_8bpp\.png"\s*\)\s*\{(.*?)\}[^\n]*\n', re.M | re.S)
PALETTE = ("radar", "signals")  # drawn in palette colours alone, no 32bpp version with a company mask


def body(text, zoom):
    """The same sprites at another zoom, which is the last argument, or the first one for signals."""
    text = re.sub(r"(template_signals_base\()1\b", rf"\g<1>{zoom}", text)
    text = re.sub(r"(template_house_\w+\([^()]*?)\b1(\s*,\s*\d+\s*\))", rf"\g<1>{zoom}\2", text)  # the height comes after the zoom
    return re.sub(r"(template_(?!signals_base|house_)\w+\([^()]*)\b1(\s*\))", rf"\g<1>{zoom}\2", text)


for path in sorted((ROOT / "baseset/nml/toyland").glob("*.pnml")):
    text = path.read_bytes().decode("utf-8").replace("\r\n", "\n")
    out, at, count = [], 0, 0
    for m in HEAD.finditer(text):
        name, folder, sheet, sprites = m.groups()
        have = [bool(re.search(p, text, re.M)) for p in (
            rf"^#ez alternative_sprites\s*\({name}, ZOOM_LEVEL_IN_4X, BIT_DEPTH_8BPP", rf"^#32 alternative_sprites\s*\({name},",
            rf"^#32 #ez alternative_sprites\s*\({name},")]
        deep = "bt32bpp" if any(w in folder + sheet for w in PALETTE) else "rm32bpp"
        files = [f"{folder}{z}/{sheet}_{kind}.png" for z in (64, 256) for kind in ("8bpp", deep)]
        if have[0] or not all((BUILD / f).exists() for f in files):
            continue
        small8, small32, big8, big32 = (f'"../{f}"' for f in files)
        mask = lambda s: "" if deep == "bt32bpp" else ", " + s
        lines = [f"#ez alternative_sprites({name}, ZOOM_LEVEL_IN_4X, BIT_DEPTH_8BPP, {big8}) {{{body(sprites, 4)}}}",
                 f"#32 alternative_sprites({name}, ZOOM_LEVEL_NORMAL, BIT_DEPTH_32BPP, {small32}{mask(small8)}) {{{sprites}}}",
                 f"#32 #ez alternative_sprites({name}, ZOOM_LEVEL_IN_4X, BIT_DEPTH_32BPP, {big32}{mask(big8)}) {{{body(sprites, 4)}}}"]
        lines = [s for s, there in zip(lines, have) if not there]
        marks = [re.match(r"(#\w+ )+", s)[0] for s in lines]  # every line of a block needs its marks
        lines = [s.replace("\n", "\n" + k) for s, k in zip(lines, marks)]
        out += [text[at:m.end()], "\n".join(lines) + "\n"]
        at, count = m.end(), count + 1
    if count:
        path.write_bytes(("".join(out) + text[at:]).encode("utf-8"))
        print(path.name, count, "blocks")
