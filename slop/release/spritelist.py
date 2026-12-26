#!/usr/bin/env python3
"""Every sprite block of the base set: where it is at 1x, where at 4x, and who drew it.

A small reader for the pnml files, templates included. The gallery, the counter and the upstream sync use it.
Usage: python3 slop/release/spritelist.py [NAME...]     prints a summary, or the blocks with these names
"""
import ast
import operator
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
UPSTREAM = (ROOT / "slop/release/UPSTREAM").read_text().strip()  # the upstream commit that our tree contains
KIND = r"(base_graphics|replacenew|replace|spriteset|font_glyph|alternative_sprites)"
HEAD = re.compile(r"\b" + KIND + r"\b\s*(\w*)\s*\(([^{;]*?)\)\s*\{")
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv}


def git(*args, binary=False, root=ROOT, check=True):
    out = subprocess.run(["git", *args], cwd=root, capture_output=True, check=check).stdout
    return out if binary else out.decode("utf-8", "replace")


class Tree:
    """The files of the working tree (commit None) or of a commit."""

    def __init__(self, commit=None, root=ROOT):
        self.commit, self.root = commit, Path(root)
        if commit:
            self.files = set(git("ls-tree", "-r", "--name-only", commit, root=root).split("\n")) - {""}
        else:
            self.files = {p.relative_to(root).as_posix() for d in ("baseset", "templates", "graphics") for p in (self.root / d).rglob("*") if p.is_file()}

    def text(self, path):
        if self.commit:
            return git("show", f"{self.commit}:{path}", root=self.root)
        return (self.root / path).read_bytes().decode("utf-8").replace("\r\n", "\n")

    def sheet(self, path):
        """Bytes of an image, fetched from Git LFS where needed."""
        if not self.commit:
            return (self.root / path).read_bytes()
        raw = git("show", f"{self.commit}:{path}", binary=True, root=self.root)
        if raw.startswith(b"version https://git-lfs"):
            raw = subprocess.run(["git", "lfs", "smudge"], cwd=self.root, input=raw, capture_output=True, check=True).stdout
        return raw


def value(node, names):
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.Name):
        return names.get(node.id, node.id)
    if isinstance(node, ast.UnaryOp):
        return -value(node.operand, names)
    if isinstance(node, ast.Call):
        return {"int": int, "min": min, "max": max}[node.func.id](*(value(a, names) for a in node.args))
    a, b = value(node.left, names), value(node.right, names)
    return OPS[type(node.op)](a, b) if not isinstance(a, str) and not isinstance(b, str) else 0


def items(text, names):
    text = text.strip().rstrip(",")
    if not text:
        return []
    return [value(e, names) for e in ast.parse("[" + re.sub(r"\s+", " ", text) + "]", mode="eval").body.elts]


def clean(text):
    """Without comments and build marks, every character still at its old place."""
    text = re.sub(r"#(?:ez|32) ", "    ", text)
    text = re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m[0]), text, flags=re.S)
    return re.sub(r"//[^\n]*", lambda m: " " * len(m[0]), text)


def close(text, start, pair="{}"):
    depth = 0
    for i in range(start, len(text)):
        depth += (text[i] == pair[0]) - (text[i] == pair[1])
        if depth == 0:
            return i
    return len(text)


def templates(text):
    out = {}
    for m in re.finditer(r"\btemplate\s+(\w+)\s*\(([^)]*)\)\s*\{", text):
        out[m[1]] = [a.strip() for a in m[2].split(",") if a.strip()], text[m.end():close(text, m.end() - 1)]
    return out


def sprites(body, known, names, image, depth=0):
    """All real sprites of a block as (image, x, y, w, h, ox, oy); None for an empty one."""
    out, i = [], 0
    while i < len(body):
        m = re.compile(r"\[|(\w+)\s*\(").search(body, i)
        if not m:
            break
        if m[0] == "[":
            end = close(body, m.start(), "[]")
            v = items(body[m.end():end], names)
            own = next((e for e in v if isinstance(e, str) and e.endswith(".png")), None)
            out.append((own or image, *v[:6]) if len(v) >= 4 else None)
        else:
            end = close(body, m.end() - 1, "()")
            if m[1] in known and depth < 12:
                params, inner = known[m[1]]
                out += sprites(inner, known, dict(zip(params, items(body[m.end():end], names))), image, depth + 1)
        i = end + 1
    return out


@dataclass
class Block:
    file: str
    name: str
    order: int  # the same name can come more than once in a file, under different parameters
    where: str = ""
    one: list = field(default_factory=list)  # sprites at 1x, 8bpp
    alt: dict = field(default_factory=dict)  # (zoom, depth) -> (sprites, mask image)

    @property
    def key(self):
        return self.file, self.name, self.order

    def big(self):
        """What the game shows at 4x: 32bpp if there is any, else 8bpp."""
        a = self.alt.get((4, 32)) or self.alt.get((4, 8))
        return a and a[0]

    def small(self):
        a = self.alt.get((1, 32))
        return a[0] if a and len(a[0]) == len(self.one) else self.one


def real(path):
    """Path from the root of the repository; pnml files count from baseset/."""
    return path.split("../", 1)[-1] if path else path


def blocks(tree):
    known = {}
    pnml = sorted(f for f in tree.files if f.startswith("baseset/") and f.endswith(".pnml"))
    texts = {f: clean(tree.text(f)) for f in pnml}
    for f in sorted(tree.files):
        if f.startswith("templates/") and f.endswith(".pnml"):
            known.update(templates(clean(tree.text(f))))
    for t in texts.values():
        known.update(templates(t))
    out = []
    for f, text in texts.items():
        mine, latest, times = {**known, **templates(text)}, {}, {}
        for m in HEAD.finditer(text):
            args = [a.strip() for a in m[3].split(",")]
            images = [real(a.strip('"')) for a in args if a.endswith('.png"')]
            body = text[m.end():close(text, m.end() - 1)]
            if m[1] == "alternative_sprites":
                b = latest.get(args[0])
                if b:
                    zoom = {"NORMAL": 1, "2X": 2, "4X": 4}.get(args[1].split("_")[-1], 0)
                    found = sprites(body, mine, {}, images[0] if images else None)
                    b.alt[zoom, 32 if "32" in args[2] else 8] = [s and (real(s[0]), *s[1:]) for s in found], images[1] if len(images) > 1 else None
                continue
            name = m[2] or args[0]
            times[name] = times.get(name, -1) + 1
            b = latest[name] = Block(f, name, times[name], args[0])
            b.one = [s and (real(s[0]), *s[1:]) for s in sprites(body, mine, {}, images[0] if images else None)]
            out.append(b)
    return out


def stem(path):
    """The sheet behind a generated image: 'a/pygen/x_bt32bpp.png' and 'a/x_shape.png' both give 'a/x'."""
    folder, _, name = path.rpartition("/")
    return folder.removesuffix("/pygen") + "/" + re.sub(r"_(8bpp|bt32bpp|rm32bpp|32bpp|palmask|shape)?(\.png)$", "", name)


def empty(s):
    return s is None or s[0] is None or "/empty" in s[0] or s[3] <= 1 or s[4] <= 1


def added_sheets():
    """Names of the 4x sheets whose sources upstream does not have."""
    theirs = Tree(UPSTREAM).files
    ours = set(git("ls-files", "-co", "--exclude-standard", "graphics").split("\n")) - {""}
    names = (stem(f).rpartition("/")[2] for f in ours - theirs if f.endswith(".png") and "/256/" in f)
    return {re.sub(r"_(overlay\w+|tilemask|regionmask)$", "", n) for n in names}


def author(block, before, added):
    """'team', 'slop', 'line' (team art that only lacked its line in the code) or 'none'."""
    big = block.big()
    if not big or all(empty(s) for s in big):
        return "none"
    old = before.get(block.key)
    if old and old.big():
        return "team"
    stems = {stem(s[0]).rpartition("/")[2] for s in big if not empty(s)}
    drawn = any(s == a or s.startswith(a + "_") for s in stems for a in added)
    return "slop" if drawn else "line"


def everything():
    now, before = blocks(Tree()), {b.key: b for b in blocks(Tree(UPSTREAM))}
    added = added_sheets()
    return [(b, author(b, before, added)) for b in now if b.name != "slop_title"]  # our name on the logo fills no gap


if __name__ == "__main__":
    import collections
    table = everything()
    if sys.argv[1:]:
        for b, who in table:
            if b.name in sys.argv[1:]:
                print(b.file, b.name, b.order, who, "\n  1x", b.small()[:3], "\n  4x", (b.big() or [])[:3])
        sys.exit()
    count, seen = collections.Counter(), set()
    for b, who in table:
        for i, s in enumerate(b.one):
            if not empty(s) and s not in seen:
                seen.add(s)
                count[who] += 1
    print(len(table), "blocks,", sum(count.values()), "different sprites:", dict(count))
