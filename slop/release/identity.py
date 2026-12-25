"""Name, identifiers and texts of the set, in one place."""
from pathlib import Path

NAME = "SLOPenGFX 2 High Res"
SHORTNAME = "SLOP"  # four letters, how OpenTTD tells base sets apart; upstream's High Def is ogFX
FILE = "SLOPenGFX2_HighRes"
URL = "https://github.com/Siupahc/slopengfx2-high-res"
UPSTREAM_URL = "https://github.com/OpenTTD/OpenGFX2"
VERSION = (Path(__file__).parent / "VERSION").read_text().strip()
DESCRIPTION = {
    "": "Unofficial fork of OpenGFX2 High Def by Zephyris. AI-made filler for the 4x zoom sprites that the OpenGFX2 team "
        "has not drawn yet; theirs replace ours as they come out. Not made or endorsed by the OpenGFX2 team. GPL v2+.",
    "fr_FR": "Fork non officiel d'OpenGFX2 High Def de Zephyris. Remplissage fait par IA pour les sprites en zoom 4x que l'équipe "
             "d'OpenGFX2 n'a pas encore dessinés ; les siens remplacent les nôtres dès qu'ils sortent. Ni fait ni approuvé par "
             "l'équipe d'OpenGFX2. GPL v2+.",
}


def number(version=VERSION):
    """0.1.0 -> 100. OpenTTD wants a whole number that grows."""
    a, b, c = (int(x) for x in version.split("."))
    return a * 10000 + b * 100 + c
