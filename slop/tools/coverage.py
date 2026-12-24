#!/usr/bin/env python3
"""List base set sprites that lack a 4x zoom version.

Reads the pnml sources only, nothing needs to be built.
Usage (from the repository root): python3 slop/tools/coverage.py [--all]
  --all  also list files that are fully covered

Columns: sprites, 4x in 32bpp, 4x in 8bpp only, no 4x.
Blocks that draw the same image regions are counted once per file set, but variants
(climates, parameters) with their own images count separately. This is an estimate from
regular expressions, not NML's own parser: check the pnml before relying on one number.
"""
import collections, glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def load(path):
    with open(path, encoding="utf8") as f:
        text = f.read().replace("#ez ", "").replace("#32 ", "")
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return re.sub(r"//[^\n]*", "", text)


def block(text, start):
    """Contents of the braces that open at text[start]."""
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[start + 1:i]
    return text[start + 1:]


def templates(text):
    return {m[1]: block(text, m.end() - 1)
            for m in re.finditer(r"\btemplate\s+(\w+)\s*\([^)]*\)\s*\{", text)}


def count(body, local, everywhere, depth=0):
    """Number of real sprites in a block, following template calls."""
    n = len(re.findall(r"\[[^\]]*\]", body))
    for m in re.finditer(r"\b(\w+)\s*\(", re.sub(r"\[[^\]]*\]", "", body)):
        inner = local.get(m[1], everywhere.get(m[1]))
        if inner is not None and depth < 12:
            n += count(inner, local, everywhere, depth + 1)
    return n


def main():
    paths = glob.glob(ROOT + "/baseset/nml/**/*.pnml", recursive=True) + glob.glob(ROOT + "/baseset/*.pnml")
    texts = {p: load(p) for p in paths}
    everywhere = {}
    for p in glob.glob(ROOT + "/templates/*.pnml"):
        everywhere.update(templates(load(p)))
    for text in texts.values():
        everywhere.update(templates(text))
    seen, total = set(), collections.Counter()
    print(f"{'file':64}{'sprites':>8}{'4x32':>7}{'4x8':>7}{'none':>7}")
    for path, text in sorted(texts.items()):
        name = os.path.relpath(path, ROOT).replace(os.sep, "/")
        local, blocks, anonymous = templates(text), {}, 0
        pattern = r"\b(base_graphics|replacenew|replace|spriteset|font_glyph|alternative_sprites)\b\s*(\w*)\s*\(([^{;]*?)\)\s*\{"
        for m in re.finditer(pattern, text):
            body, args = block(text, m.end() - 1), m[3]
            first = args.split(",")[0].strip()
            if m[1] == "alternative_sprites":
                entry = blocks.setdefault(first, {"n": 0, "alts": set(), "key": None})
                if "IN_4X" in args:
                    entry["alts"].add("32" if "32BPP" in args else "8")
                continue
            anonymous += 1
            key = m[2] or (first if m[1] == "spriteset" else f"anonymous{anonymous}")
            entry = blocks.setdefault(key, {"n": 0, "alts": set(), "key": None})
            entry["n"] += count(body, local, everywhere)
            images = tuple(re.findall(r'"([^"]+\.png)"', args + body))
            if images:
                entry["key"] = (images, re.sub(r"\s", "", body))
        c = collections.Counter()
        for entry in blocks.values():
            if entry["key"] is not None:
                if entry["key"] in seen:
                    continue
                seen.add(entry["key"])
            c["n"] += entry["n"]
            c["32" if "32" in entry["alts"] else "8" if entry["alts"] else "none"] += entry["n"]
        total.update(c)
        if c["none"] or (c["n"] and "--all" in sys.argv):
            print(f"{name:64}{c['n']:8}{c['32']:7}{c['8']:7}{c['none']:7}")
    print(f"{'TOTAL':64}{total['n']:8}{total['32']:7}{total['8']:7}{total['none']:7}")


if __name__ == "__main__":
    main()
