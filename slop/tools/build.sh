#!/bin/bash
# Builds the High Def set in a clone inside WSL (building on /mnt/c is slow and has CRLF makefiles).
# Usage, from Git Bash:  MSYS_NO_PATHCONV=1 wsl.exe bash /mnt/c/.../slop/tools/build.sh [CLONE]
# Takes the last commit of the slop branch plus uncommitted changes. The repository itself is only read.
set -euo pipefail
SRC=$(cd "$(dirname "$0")/../.." && pwd)
CLONE=${1:-$HOME/slopengfx2/work}
T=$HOME/slopengfx2/tools
export PATH=$T/bin:$T/venv/bin:/usr/local/bin:/usr/bin:/bin:/mnt/c/Program\ Files/Git/cmd
[ -d "$CLONE" ] || git clone -q -b slop "$SRC" "$CLONE"
cd "$CLONE"
git fetch -q origin slop
# Without the refresh, reset rewrites every file of a copied clone, and new dates mean a full rebuild.
git update-index -q --refresh || true
git reset -q --hard origin/slop
# Windows git knows what is dirty without hashing every image again.
git.exe -C "$(wslpath -w "$SRC")" status --porcelain -uall | tr -d '\r' | while IFS= read -r l; do
	f=${l:3}
	if [ ! -e "$SRC/$f" ]; then rm -f "$f"; continue; fi
	mkdir -p "$(dirname "$f")"
	case "$f" in
		*.png|*.pdn) cmp -s "$SRC/$f" "$f" || cp "$SRC/$f" "$f" ;;
		*) tr -d '\r' < "$SRC/$f" > /tmp/slop_sync; cmp -s /tmp/slop_sync "$f" || cp /tmp/slop_sync "$f" ;;
	esac
done
ls graphics/vehicles/64/*_8bpp.png > /dev/null 2>&1 || bash slop/tools/prewarm_graphics.sh "$CLONE" > /dev/null 2>&1
rm -f baseset/OpenGFX2_HighDef-*
make baseset_highdef > build.log 2>&1 || { tail -30 build.log; exit 1; }
ls -l baseset/*32ez.grf baseset/*.obg baseset/OpenGFX2_HighDef-*
