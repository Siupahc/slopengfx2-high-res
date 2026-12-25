#!/usr/bin/env python3
"""Pictures that show every sprite we added, original 1x above, 4x below, and the counts in the README.

Usage: python3 slop/release/gallery.py [BUILD_DIR]      BUILD_DIR holds the generated images, after a build
Writes slop/gallery/*.webp and *.md, and the part of README.md between the 'counts' marks. Only changed files are rewritten.
"""
import collections
import io
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from spritelist import ROOT, empty, everything

BUILD = Path(sys.argv[1]) if len(sys.argv) > 1 and __name__ == "__main__" else ROOT
OUT = ROOT / "slop/gallery"
GROUND, LINE = np.array((92, 132, 72), np.uint8), np.array((60, 92, 48), np.uint8)
WIDTH, HEIGHT = 1600, 3200

# title, file name, words of the pnml file name (first match wins)
GROUPS = [
    ("User interface", "", r"gui|cursor|faces|logos|flags|preview|font|icons"),
    ("Toyland", "", r"toyland"),
    ("Lorries, buses and trams", "road-vehicles", r"road-vehicles"),
    ("Trains", "trains", r"rail-vehicles|pass-waggon"),
    ("Ships", "ships", r"ships"),
    ("Aircraft and disasters", "aircraft", r"aircraft|disaster|ufo"),
    ("Airports", "airports", r"airport"),
    ("Industries", "industries", r"industr|oil|farm|mine|factory|mill|forest|power|refinery|plantation|bank|water-tower|water-supply|diamond|lumber"),
    ("Houses, headquarters and objects", "houses", r"house|hq|church|statue|objects|town|build"),
    ("Smoke, explosions and effects", "effects", r"smoke|effect|explosion"),
    ("Trees", "trees", r"tree"),
    ("Signals", "signals", r"signal"),
    ("Depots, docks, canals and bridges", "infrastructure", r"dock|depot|canal|lock|aqueduct|bridge|station|tunnel|rail|road|monorail|maglev|tram"),
    ("Terrain and water", "terrain", r""),
]


def group(block):
    # by the sheet first: one pnml file can hold several kinds of things
    names = [s[0] for s in block.one if not empty(s)]
    sheet = names[0] if names else ""
    for words, title in ((r"/disaster_", 5), (r"/vehicles/.*/road_", 2), (r"/vehicles/.*/rail_", 3), (r"/signals/", 11), (r"/trees/", 10),
                         (r"/effects/", 9), (r"/industries/", 7), (r"/towns/", 8), (r"/bridges/|/stations/general/(?!.*air)", 12), (r"/terrain/", 13)):
        if re.search(words, sheet) and "toyland" not in block.file + sheet:
            return title
    name = block.file.rpartition("/")[2] + ("toyland" if "toyland" in block.name + sheet else "")
    return next(i for i, g in enumerate(GROUPS) if re.search(g[2], name))


sheets, PALETTE = {}, []


def image(path):
    if path not in sheets:
        try:
            im = Image.open(BUILD / path)
            if im.mode == "P":
                if not PALETTE:
                    PALETTE.append(np.array(im.getpalette()[:768], np.uint8).reshape(-1, 3))
                sheets[path] = "P", np.asarray(im)
            else:
                sheets[path] = "RGBA", np.asarray(im.convert("RGBA"))
        except FileNotFoundError:
            print("missing:", path, file=sys.stderr)
            sheets[path] = None
    return sheets[path]


def cut(sprite, mask=None):
    """RGBA picture of one sprite as the game shows it, company colours included."""
    if empty(sprite) or not (sheet := image(sprite[0])):
        return None
    x, y, w, h = (int(v) for v in sprite[1:5])
    a = sheet[1][y:y + h, x:x + w]
    if a.size == 0:
        return None
    if sheet[0] == "P":
        return np.dstack([PALETTE[0][a], np.where(a == 0, 0, 255).astype(np.uint8)])
    a = a.copy()
    if mask and (m := image(mask)) and m[0] == "P":
        i = m[1][y:y + h, x:x + w]
        if i.shape == a.shape[:2]:
            light = a[..., :3].max(-1).astype(float) / 128
            coloured = np.clip(PALETTE[0][i] * light[..., None], 0, 255).astype(np.uint8)
            a[..., :3] = np.where((i > 0)[..., None], coloured, a[..., :3])
    a[(a[..., :3] == (0, 0, 255)).all(-1), 3] = 0
    return a


def on_ground(a, ground=GROUND):
    alpha = a[..., 3:] / 255
    return np.rint(a[..., :3] * alpha + ground * (1 - alpha)).astype(np.uint8)


def pairs(block):
    """The (1x enlarged, 4x) pictures of a block, trimmed alike."""
    small, big = block.small(), block.big()
    masks = [block.alt.get((1, 32), (0, None))[1] if small is not block.one else None,
             block.alt[4, 32][1] if (4, 32) in block.alt else None]
    for s, b in zip(small, big):
        p, q = cut(s, masks[0]), cut(b, masks[1])
        if p is None or q is None:
            continue
        p = p.repeat(4, 0).repeat(4, 1)
        h, w = max(p.shape[0], q.shape[0]), max(p.shape[1], q.shape[1])
        p, q = (np.pad(a, ((0, h - a.shape[0]), (0, w - a.shape[1]), (0, 0))) for a in (p, q))
        seen = (p[..., 3] > 0) | (q[..., 3] > 0)
        if not seen.any():
            continue
        ys, xs = np.where(seen.any(1))[0], np.where(seen.any(0))[0]
        yield tuple(a[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1] for a in (p, q))


def strip(some, gap=8):
    """One card: the 1x sprites in a row, the 4x ones underneath."""
    h, w = max(p.shape[0] for p, _ in some), sum(p.shape[1] + gap for p, _ in some) + gap
    card = np.empty((2 * h + 3 * gap, w, 3), np.uint8)
    card[:] = GROUND
    x = gap
    for p, q in some:
        for a, bottom in ((p, gap + h), (q, 2 * gap + 2 * h)):
            card[bottom - a.shape[0]:bottom, x:x + a.shape[1]] = on_ground(a)
        x += p.shape[1] + gap
    return card


def cards(found, width=WIDTH):
    row, used = [], 0
    for pair in found:
        w = pair[0].shape[1] + 8
        if row and used + w > width - 8:
            yield strip(row)
            row, used = [], 0
        row.append(pair)
        used += w
    if row:
        yield strip(row)


def pages(all_cards):
    """Cards side by side in lines, lines on pages."""
    page, height, line, used = [], 0, [], 0

    def finish(line):
        h = max(c.shape[0] for c in line)
        out = np.empty((h + 4, WIDTH, 3), np.uint8)
        out[:] = GROUND
        out[h:] = LINE
        x = (WIDTH - sum(c.shape[1] + 4 for c in line)) // 2 if len(line) > 1 else 0
        for c in line:
            out[:c.shape[0], x:x + c.shape[1]] = c
            x += c.shape[1]
            if x < WIDTH - 4:
                out[:h, x:x + 4] = LINE
                x += 4
        return out
    all_cards = list(all_cards)
    if all_cards and max(c.shape[0] for c in all_cards) > 2.5 * min(c.shape[0] for c in all_cards):
        all_cards.sort(key=lambda c: -(c.shape[0] // 60))  # buildings: cards of the same height go together
    for c in [*all_cards, None]:
        if line and (c is None or used + c.shape[1] > WIDTH):
            block = finish(line)
            if page and height + block.shape[0] > HEIGHT:
                yield np.vstack(page)
                page, height = [], 0
            page.append(block)
            height += block.shape[0]
            line, used = [], 0
        if c is not None:
            line.append(c)
            used += c.shape[1] + 4
    if page:
        yield np.vstack(page)


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    data = data.encode("utf-8") if isinstance(data, str) else data
    if not path.exists() or path.read_bytes().replace(b"\r\n", b"\n") != data.replace(b"\r\n", b"\n"):
        path.write_bytes(data)
    return path


def webp(path, a):
    buffer = io.BytesIO()
    Image.fromarray(a).save(buffer, "WEBP", quality=92, method=6)
    return write(path, buffer.getvalue())


def main():
    # Toyland comes last: what it shares with the other climates belongs to them.
    table, count = sorted(everything(), key=lambda x: group(x[0]) == 1), collections.defaultdict(collections.Counter)
    seen, shown, blocks = set(), set(), collections.defaultdict(list)
    for b, who in table:
        g = group(b)
        for s in b.one:
            if not empty(s) and s[:5] not in seen:
                seen.add(s[:5])
                count[g][who] += 1
        if who == "slop":
            blocks[g].append(b)
    keep, index = set(), []
    for g, (title, name, _) in sorted(enumerate(GROUPS), key=lambda x: x[0] == 1):
        if not blocks[g]:
            continue
        name = name or title.lower().replace(" ", "-")
        found = []
        for b in blocks[g]:
            new = [p for p in pairs(b) if (k := (p[0].tobytes(), p[1].tobytes())) not in shown and not shown.add(k)]
            if new:
                found += list(cards(new))
        files = [webp(OUT / f"{name}-{i + 1}.webp", a) for i, a in enumerate(pages(found))]
        n = count[g]["slop"]
        text = f"# {title}\n\n{n} sprites. Above: the original 1x sprite, enlarged four times. Below: our 4x sprite.\n\n[All categories](README.md)\n\n"
        text += "\n".join(f"![{title}, page {i + 1}]({f.name})" for i, f in enumerate(files)) + "\n"
        keep |= {*files, write(OUT / f"{name}.md", text)}
        index.append(f"| [{title}]({name}.md) | {n} |")
        print(title, n, len(files), "pages", f"{sum(f.stat().st_size for f in files) / 1e6:.1f} MB")
    keep.add(write(OUT / "README.md", "# Every sprite that SLOPenGFX 2 adds\n\nEach page shows the original 1x sprite above and our 4x sprite below. "
                   "All pages are made by `slop/release/gallery.py` from the images of the build.\n\n| Category | Sprites |\n|---|---|\n" + "\n".join(index) + "\n"))
    for old in OUT.glob("*"):
        if old not in keep and old.name not in ("poster.webp",) and not old.name.startswith("ingame-"):
            old.unlink()

    total = sum(count.values(), collections.Counter())
    drawn = total["team"] + total["line"]
    lines = ["| | Drawn by the OpenGFX2 team | AI filler | Still 1x |", "|---|---:|---:|---:|"]
    for g, (title, name, _) in sorted(enumerate(GROUPS), key=lambda x: (x[0] < 2, x[0])):
        c = count[g]
        lines.append(f"| {title} | {c['team'] + c['line']} | {c['slop']} | {c['none']} |")
    lines.append(f"| **All** | **{drawn}** | **{total['slop']}** | **{total['none']}** |")
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    new = re.sub(r"(<!-- counts -->\n).*?(<!-- /counts -->)", lambda m: m[1] + "\n".join(lines) + "\n" + m[2], text, flags=re.S)
    if new != text:
        readme.write_text(new, encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
