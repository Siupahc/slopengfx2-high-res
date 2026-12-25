#!/usr/bin/env python3
"""Saves and restores the generated images, so that a build elsewhere does not start from zero.

Usage: python3 slop/release/cache.py save|restore FILE.tar     from the root of a checkout
The build compares dates of files, but a fresh checkout has none that mean anything. So the archive also lists the
content of every source: what is unchanged gets an old date, what changed gets today's and is made again.
"""
import json
import os
import subprocess
import sys
import tarfile
import time
from pathlib import Path

LIST, FONTS = Path("sources.json"), Path("graphics/fonts/openttd-ttf")


def tracked():
    """Path -> content id. For LFS files that is the id of the pointer, the same everywhere."""
    out = subprocess.run(["git", "ls-files", "-s", "-z"], capture_output=True, check=True).stdout.decode()
    return {line.split("\t", 1)[1]: line.split()[1] for line in out.split("\0") if line}


def save(archive):
    out = subprocess.run(["git", "ls-files", "-oi", "--exclude-standard", "-z", "graphics", "baseset"], capture_output=True, check=True).stdout.decode()
    keep = [p for p in out.split("\0") if p and "__pycache__" not in p and not p.endswith((".tar", ".zip", ".obg", ".grf", ".log"))
            and not p.startswith(FONTS.as_posix())]
    keep += [p for p in ("graphics_4.tmp",) if os.path.exists(p)]
    LIST.write_text(json.dumps(tracked()))
    with tarfile.open(archive, "w") as tar:
        tar.add(LIST)
        for p in sorted(keep):
            tar.add(p, recursive=False)
        if FONTS.exists():
            tar.add(FONTS)
    LIST.unlink()
    print(len(keep), "files,", os.path.getsize(archive) // 10**6, "MB")


def restore(archive):
    with tarfile.open(archive) as tar:
        tar.extractall(".", filter="tar")
    before, now = json.loads(LIST.read_text()), time.time()
    LIST.unlink()
    fresh = 0
    for path, content in tracked().items():
        same = before.get(path) == content
        fresh += not same and path.startswith(("graphics/", "baseset/", "templates/"))
        if os.path.exists(path):
            stamp = 946684800 if same else now  # the year 2000, or now
            os.utime(path, (stamp, stamp))
    print(fresh, "sources are new or changed")


if __name__ == "__main__":
    {"save": save, "restore": restore}[sys.argv[1]](sys.argv[2])
