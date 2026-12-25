#!/usr/bin/env python3
"""Turns the built GRF files into our own base set, with its own name, identifier and texts.

Usage, after 'make baseset_highdef' or slop/tools/build.sh:  python3 slop/release/package.py [BUILD_DIR] [OUT_DIR]
Upstream's makefile stays as it is, so the package it makes itself still says OpenGFX2: never publish that one.
"""
import re
import sys
import tarfile
import zipfile
from pathlib import Path

from identity import DESCRIPTION, FILE, NAME, SHORTNAME, URL, VERSION, number

PARTS = {"base": "ogfx21_base", "arctic": "ogfx2c_arctic", "tropical": "ogfx2h_tropical", "toyland": "ogfx2t_toyland",
         "logos": "ogfx2i_logos", "extra": "ogfx2e_extra"}


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[2])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else root / "dist"
    out.mkdir(parents=True, exist_ok=True)
    built = root / "baseset"
    lines = ["[metadata]", f"name        = {NAME}", f"shortname   = {SHORTNAME}", f"version     = {number()}", "palette     = DOS",
             "blitter     = 32bpp", f"url         = {URL}"]
    lines += [f"description{'.' + lang if lang else ''} = {text} [{VERSION}]" for lang, text in DESCRIPTION.items()]
    lines += ["", "[files]"] + [f"{kind} = slop2_{kind}.grf" for kind in PARTS] + ["", "[md5s]"]
    for kind, name in PARTS.items():
        md5 = (built / f"{name}_32ez.md5").read_text().split()[0]
        assert re.fullmatch("[0-9a-f]{32}", md5), md5
        lines.append(f"slop2_{kind}.grf = {md5}")
    lines += ["", "[origin]", f"default = Download it from {URL}/releases", ""]
    (out / "slopengfx2.obg").write_text("\n".join(lines), encoding="utf-8", newline="\n")

    top = f"{FILE}-{VERSION}"
    pack = out / f"{top}.tar"
    files = {out / "slopengfx2.obg": "slopengfx2.obg", root / "README.md": "readme.txt", root / "LICENSE": "license.txt",
             root / "slop/CHANGELOG.md": "changelog.txt", root / "credits.md": "credits.txt",
             **{built / f"{name}_32ez.grf": f"slop2_{kind}.grf" for kind, name in PARTS.items()}}
    with tarfile.open(pack, "w", format=tarfile.USTAR_FORMAT) as tar:
        for source, name in files.items():
            info = tar.gettarinfo(source, f"{top}/{name}")
            info.uid = info.gid = 0
            info.uname = info.gname = ""
            info.mode = 0o644
            with open(source, "rb") as f:
                tar.addfile(info, f)
    with zipfile.ZipFile(out / f"{top}.zip", "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.write(pack, pack.name)
    for p in (pack, out / f"{top}.zip"):
        print(p, f"{p.stat().st_size / 1e6:.0f} MB")


if __name__ == "__main__":
    main()
