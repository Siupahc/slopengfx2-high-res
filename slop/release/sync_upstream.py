#!/usr/bin/env python3
"""Brings in the news from OpenGFX2. Where the team has drawn a 4x sprite, theirs replaces ours.

Usage: python3 slop/release/sync_upstream.py [REF] [--report FILE] [--no-commit]     REF is upstream/main by default
Needs a clean working tree and git 2.40. Ends with 0 when done, 10 when there is nothing new, 3 when a person has to help.

How it decides, for every sprite block that we filled:
- the team has a 4x version: ours goes, whatever the name of their sheet
- theirs is only the 1x sprite enlarged (they keep those in unfinished sheets): ours stays
- the team changed the 1x sprite: ours stays, and the report asks to look at it
Everything else is a normal three-way merge from the commit in slop/release/UPSTREAM to REF. The history of upstream
is not carried over, only its result; the commit message names the authors.
"""
import io
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image

import spritelist as sl
from spritelist import HEAD, ROOT, Tree, blocks, clean, close, empty, git, stem

OURS = ("README.md", "CLAUDE.md", ".github/", "slop/", ".gitattributes")  # never taken from upstream
HERE = ROOT / "slop/release"


def statements(text):
    """Every 4x statement as (name, order, start, end), whole lines."""
    bare, times, out = clean(text), {}, []
    for m in HEAD.finditer(bare):
        args = [a.strip() for a in m[3].split(",")]
        if m[1] != "alternative_sprites":
            name = m[2] or args[0]
            times[name] = times.get(name, -1) + 1
        elif args[1] == "ZOOM_LEVEL_IN_4X" and args[0] in times:
            end = text.find("\n", close(bare, m.end() - 1))
            out.append((args[0], times[args[0]], text.rfind("\n", 0, m.start()) + 1, len(text) if end < 0 else end + 1))
    return out


def by_block(text):
    out = {}
    for name, order, a, b in statements(text):
        out.setdefault((name, order), []).append(text[a:b])
    return out


def same(s):
    return re.sub(r"\s+", "", s)


def reinsert(head, old, new):
    """Upstream's new file with our 4x statements and templates put back in: for files that git cannot merge."""
    new = new if new.endswith("\n") else new + "\n"
    ours, before, now = by_block(head), by_block(old), by_block(new)
    known = {same(s) for some in (*before.values(), *now.values()) for s in some}
    # the end of every block: behind its last statement, whatever the zoom
    bare, times, ends = clean(new), {}, {}
    for m in HEAD.finditer(bare):
        args = [a.strip() for a in m[3].split(",")]
        name = args[0] if m[1] == "alternative_sprites" else m[2] or args[0]
        if m[1] != "alternative_sprites":
            times[name] = times.get(name, -1) + 1
        ends[name, times.get(name, 0)] = new.find("\n", close(bare, m.end() - 1)) + 1 or len(new)
    put, lost = [], []
    for key, some in ours.items():
        extra = "".join(s for s in some if same(s) not in known)
        if extra:
            (put.append((ends[key], extra)) if key in ends else lost.append(key))
    for at, extra in sorted(put, reverse=True):
        new = new[:at] + extra + new[at:]
    mine = {n for n in sl.templates(clean(head)) if n not in sl.templates(clean(old)) and n not in sl.templates(clean(new))}
    found = ""
    for m in re.finditer(r"^[ \t]*template\s+(\w+)\s*\([^)]*\)\s*\{", clean(head), re.M):
        if m[1] in mine:
            found += head[m.start():close(clean(head), m.end() - 1) + 1] + "\n"
    return found + new, lost


def forgotten(head, old, result):
    """Lines of ours that did not make it into the result: changes of ours that reinsert knows nothing about."""
    have = {same(s) for s in (*old.split("\n"), *result.split("\n"))}
    return [s.strip() for s in head.split("\n") if same(s) and same(s) not in have]


def source(tree, path):
    """The drawing behind a generated image, or None if several sheets go into it."""
    base = stem(path)
    return next((f for f in (base + e for e in ("_32bpp.png", "_shape.png", "_8bpp.png")) if f in tree.files), path if path in tree.files else None)


pictures = {}


def crop(tree, sprite):
    path = source(tree, sprite[0])
    if not path:
        return None
    if (tree.commit, path) not in pictures:
        pictures[tree.commit, path] = np.asarray(Image.open(io.BytesIO(tree.sheet(path))).convert("RGBA"))
    x, y, w, h = (int(v) for v in sprite[1:5])
    return pictures[tree.commit, path][y:y + h, x:x + w]


def enlarged(tree, some):
    """True if these 4x sprites are nothing but 1x pixels made four times as large."""
    cells = broken = 0
    for s in some:
        if empty(s):
            continue
        a = crop(tree, s)
        if a is None:
            return False
        h, w = a.shape[0] // 4, a.shape[1] // 4
        c = a[:h * 4, :w * 4].reshape(h, 4, w, 4, 4)
        flat = (c == c[:, :1, :, :1]).all(axis=(1, 3, 4))
        blank = flat & ((c[:, 0, :, 0, 3] == 0) | (c[:, 0, :, 0, :3] == (0, 0, 255)).all(-1) | (c[:, 0, :, 0, :3] == 255).all(-1))
        cells += (~blank).sum()
        broken += (~flat).sum()
    return cells > 0 and broken < .002 * cells


def show(tree, path):
    try:
        return tree.text(path)
    except subprocess.CalledProcessError:
        return None


def main():
    words = [a for a in sys.argv[1:] if not a.startswith("--")]
    report_file = Path(sys.argv[sys.argv.index("--report") + 1]) if "--report" in sys.argv else None
    if report_file:
        words.remove(str(sys.argv[sys.argv.index("--report") + 1]))
    if git("status", "--porcelain", "-uno").strip():
        sys.exit("The working tree has changes: commit them first.")
    old, new = sl.UPSTREAM, git("rev-parse", (words or ["upstream/main"])[0] + "^{commit}").strip()
    if subprocess.run(["git", "merge-base", "--is-ancestor", new, old], cwd=ROOT).returncode == 0:
        print("Nothing new upstream.")
        sys.exit(10)
    base = git("merge-base", old, new).strip()  # differs from old only when REF is a side branch, for a rehearsal
    rehearsal = base != old
    changed = [f for f in git("diff", "--name-only", base, new).split("\n") if f]
    # every changed file in LFS, sources too: we could not push a commit without them
    stored = [f for f in changed if f.endswith((".png", ".gif", ".pdn", ".ase", ".blend"))]
    for i in range(0, len(stored), 400):
        subprocess.run(["git", "lfs", "fetch", "upstream", new, "--include", ",".join(stored[i:i + 400]), "--exclude", ""], cwd=ROOT, check=True)
    head, was, now = Tree("HEAD"), Tree(base), Tree(new)
    help_wanted, notes = [], []

    # what happens to every block that we filled
    before = {b.key: b for b in blocks(Tree(old))}
    added = sl.added_sheets()
    after = {b.key: b for b in blocks(now)}
    replaced, kept, enlargements = [], [], set()
    for b in blocks(head):
        who = sl.author(b, before, added)
        if who not in ("slop", "line"):
            continue
        theirs = after.get(b.key)
        if theirs and theirs.big() and not all(empty(s) for s in theirs.big()):
            if enlarged(now, theirs.big()):
                enlargements.add(b.key)
                kept.append(b)
            else:
                replaced.append((b, theirs))
        else:
            kept.append(b)

    # merge
    run = subprocess.run(["git", "merge-tree", "--write-tree", "--name-only", "--no-messages", f"--merge-base={base}", "HEAD", new],
                         cwd=ROOT, capture_output=True, text=True)
    if run.returncode > 1:
        sys.exit(run.stderr)
    tree, *clashes = run.stdout.split("\n")
    clashes = sorted({c for c in clashes if c})
    subprocess.run(["git", "read-tree", "-m", "-u", "HEAD", tree], cwd=ROOT, check=True, env={**os.environ, "GIT_LFS_SKIP_SMUDGE": "1"})

    files = {"HEAD": head.files, new: now.files}

    def take(commit, path):
        if path in files[commit]:
            subprocess.run(["git", "checkout", "-q", commit, "--", path], cwd=ROOT, check=True)
        else:
            subprocess.run(["git", "rm", "-q", "-f", "--ignore-unmatch", "--", path], cwd=ROOT, check=True)

    for path in sorted({*clashes, *(f for f in changed if f.startswith(OURS))}):
        if path.startswith(OURS):
            take("HEAD", path)
        elif path.startswith("graphics/") and path.endswith((".png", ".pdn", ".gif", ".ase", ".blend")):
            take(new, path)
        elif path.endswith(".pnml") and path in now.files and path in head.files and not path.endswith("extra-header.pnml"):
            text, lost = reinsert(head.text(path), show(was, path) or "", now.text(path))
            (ROOT / path).write_text(text, encoding="utf-8", newline="\n")
            notes.append(f"`{path}` could not be merged by git: upstream's file, with our 4x lines put back in")
            help_wanted += [f"`{path}`: block {k} is gone upstream, our 4x line was dropped" for k in lost]
            left = forgotten(head.text(path), show(was, path) or "", text)
            if left:
                help_wanted.append(f"`{path}`: {len(left)} lines of ours are missing after the merge, the first is `{left[0]}`")
        elif path == "CHANGELOG.md":
            take(new, path)
        else:
            take("HEAD", path)
            help_wanted.append(f"`{path}` changed on both sides, ours was kept: merge it by hand")
    if "README.md" in now.files:
        (ROOT / "docs/README-OpenGFX2.md").write_bytes(git("show", f"{new}:README.md", binary=True))

    # our sheets that stay although upstream now uses their name get another one
    clash = {f for f in clashes if f.startswith("graphics/") and "/256/" in f and f in head.files and f in now.files}
    move = {}
    for b in kept:
        for s in b.big():
            if not empty(s):
                for f in clash:
                    if stem(f) == stem(s[0]):
                        move[stem(f)] = stem(f) + "_slop"
    for f in clash:
        if stem(f) in move:
            to = ROOT / f.replace(stem(f), move[stem(f)], 1)
            to.write_bytes(head.sheet(f))
            notes.append(f"our `{f}` is now `{to.name}`, because upstream uses that name")
            if f.endswith("_shape.png"):  # overlays, masks and the lists in generate_graphics.py go by the name of the sheet
                help_wanted.append(f"`{to.name}` is a building: give it its overlays and masks, and its place in `generate_graphics.py`")

    # one 4x version per block
    gone = {b.key for b, _ in replaced}
    stay = {b.key for b in kept}
    for path in sorted({k[0] for k in gone | stay} | {f for f in changed if f.endswith(".pnml") and (ROOT / f).exists()}):
        if not (ROOT / path).exists():
            continue
        text = (ROOT / path).read_bytes().decode("utf-8").replace("\r\n", "\n")
        theirs = {k: [same(s) for s in v] for k, v in by_block(show(now, path) or "").items()}
        cut, seen = [], []
        for name, order, a, b in statements(text):
            key, line = (path, name, order), same(text[a:b])
            upstream = theirs.get((name, order), []).count(line)
            if (key in gone and not upstream) or (key in enlargements and upstream) or seen.count((key, line)) >= max(upstream, 1):  # upstream has a few lines twice
                cut.append((a, b))
            seen.append((key, line))
        for a, b in reversed(cut):
            text = text[:a] + text[b:]
        for name, order, a, b in reversed(statements(text)):
            if (path, name, order) in stay:
                part = text[a:b]
                for one, two in move.items():
                    folder, _, tail = one.rpartition("/")
                    part = re.sub(rf"({re.escape(folder)}/(?:pygen/)?){re.escape(tail)}(?=_\w+\.png)", rf"\g<1>{two.rpartition('/')[2]}", part)
                text = text[:a] + part + text[b:]
        (ROOT / path).write_bytes(text.encode("utf-8"))

    # sheets that nothing uses any more; buildings are left alone, their parts depend on each other
    used = {stem(s[0]) for b in blocks(Tree()) for s in (*b.one, *(q for v in b.alt.values() for q in v[0])) if not empty(s)}
    for f in sorted(head.files - was.files - now.files):
        if f.startswith("graphics/") and "/256/" in f and f.endswith(("_32bpp.png", "_palmask.png")) and stem(f) not in used \
                and any(stem(f) == stem(s[0]) for b, _ in replaced for s in b.big() if not empty(s)):
            subprocess.run(["git", "rm", "-q", "-f", f], cwd=ROOT, check=True)
            notes.append(f"removed `{f}`, no longer used")

    # 1x sprites that changed under our 4x version
    sheets = {stem(f) for f in changed if "/64/" in f and f in was.files}
    stale = []
    for b in kept:
        for one, two in zip(b.one, after[b.key].one if b.key in after else []):
            if empty(one) or empty(two) or stem(one[0]) not in sheets:
                continue
            p, q = crop(was, one), crop(now, two)
            if p is None or q is None or p.shape != q.shape or (p != q).any():
                stale.append(b)
                break

    # never less than before
    have = {b.key: b for b in blocks(Tree())}
    for b in kept:
        if not (have.get(b.key) and have[b.key].big()):
            help_wanted.append(f"{b.key}: lost its 4x version")
    for key, b in after.items():
        if b.big() and key not in enlargements and not (have.get(key) and have[key].big()):
            help_wanted.append(f"{key}: upstream's 4x version did not arrive")

    authors = sorted({a for a in git("log", "--format=%an", f"{base}..{new}").split("\n") if a})
    count = sum(sum(not empty(s) for s in b.one) for b, _ in replaced)
    major, minor, patch = (int(v) for v in (HERE / "VERSION").read_text().split("."))
    version = f"{major}.{minor}.{patch + 1}"
    (HERE / "VERSION").write_text(version + "\n", newline="\n")
    if not rehearsal:
        (HERE / "UPSTREAM").write_text(new + "\n", newline="\n")
    log = ROOT / "slop/CHANGELOG.md"
    title, _, rest = log.read_text(encoding="utf-8").partition("\n## ")
    log.write_text(f"{title}\n## {version} ({date.today()})\n\n- Brought up to OpenGFX2 `{new[:7]}` ({', '.join(authors)})\n"
                   + (f"- {count} AI sprites replaced by the ones the OpenGFX2 team has drawn\n" if count else "") + f"\n## {rest}", encoding="utf-8", newline="\n")

    lines = ["**Rehearsal** with a side branch, do not merge.", ""] if rehearsal else []
    lines += [f"OpenGFX2 moved from `{old[:7]}` to `{new[:7]}`. This would become version **{version}**.", "",
             "Changes upstream:", *(f"- {s}" for s in git("log", "--format=%s (%an)", f"{base}..{new}").split("\n")[:40] if s), ""]
    lines += [f"## {count} of our sprites replaced by the team's", ""] + listing(b for b, _ in replaced)
    if stale:
        lines += ["## The 1x changed, ours may need a new drawing", ""] + listing(stale)
    if enlargements:
        lines += ["## Upstream only has the 1x enlarged, ours stays", ""] + listing(b for b in kept if b.key in enlargements)
    if notes:
        lines += ["## Done on the way", ""] + [f"- {n}" for n in notes] + [""]
    if help_wanted:
        lines += ["## Needs a person", ""] + [f"- {n}" for n in help_wanted] + [""]
    board = before_after(replaced, head, now)
    if board is not None:
        path = ROOT / f"slop/docs/sync/{version}.webp"
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(board).save(path, "WEBP", lossless=True)
        lines += [f"Original 1x, ours, the team's: `{path.relative_to(ROOT).as_posix()}`", ""]
    report = "\n".join(lines)
    (report_file.write_text(report, encoding="utf-8") if report_file else print(report))
    subprocess.run(["git", "-c", "core.safecrlf=false", "add", "-A", "baseset", "templates", "graphics", "slop", "docs"], cwd=ROOT, check=True)
    if "--no-commit" not in sys.argv:
        message = f"Update to OpenGFX2 {new[:7]}, version {version}\n\nUpstream authors: {', '.join(authors)}\n{count} of our sprites replaced by theirs."
        subprocess.run(["git", "commit", "-q", "-m", message], cwd=ROOT, check=True)
    sys.exit(3 if help_wanted else 0)


def listing(some):
    """Block names per file, so that hundreds of them stay readable."""
    files = {}
    for b in some:
        files.setdefault(b.file.rpartition("/")[2], []).append(f"`{b.name}`")
    return [f"- {f}: {', '.join(names[:12])}{f' and {len(names) - 12} more' if len(names) > 12 else ''}" for f, names in files.items()] + [""]


def before_after(replaced, head, now, limit=24):
    """1x, ours and theirs in three rows per block; only for sprites that are drawn directly, buildings need a build."""
    rows = []
    for b, theirs in replaced:
        part = []
        for s, o, t in zip(b.one, b.big(), theirs.big()):
            if empty(s):
                continue
            trio = crop(now, s), crop(head, o), crop(now, t)
            if any(a is None for a in trio) or "_shape" in (source(now, t[0]) or ""):
                break
            part.append((trio[0].repeat(4, 0).repeat(4, 1), trio[1], trio[2]))
        if part and len(rows) < limit:
            h, w = max(a.shape[0] for p in part for a in p), max(a.shape[1] for p in part for a in p)
            rows.append(np.vstack([np.hstack([np.pad(p[i][..., :3], ((0, h - p[i].shape[0]), (0, w - p[i].shape[1] + 4), (0, 0)), constant_values=255)
                                              for p in part[:8]]) for i in range(3)]))
    if not rows:
        return None
    width = max(r.shape[1] for r in rows)
    out = np.vstack([np.pad(r, ((0, 10), (0, width - r.shape[1]), (0, 0)), constant_values=255) for r in rows])
    out[(out == (0, 0, 255)).all(-1)] = (92, 132, 72)
    return out


if __name__ == "__main__":
    main()
