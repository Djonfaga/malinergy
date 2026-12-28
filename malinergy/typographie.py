"""Les espaces et les apostrophes du français.

Le français met une espace insécable avant les signes doubles et des apostrophes
courbes. Écrites à la main, ces espaces manquent une fois sur deux ; elles sont
donc corrigées, et contrôlées, ici.
"""

from __future__ import annotations

import re

INSECABLE = "\u00a0"
FINE = "\u202f"
_ESPACES = f"[ {INSECABLE}{FINE}]"
_UNITES = "%|MW|GWh|MWh|kWh|kW|MWc|kWc|kV|km|h|Hz|FCFA|milliards?|millions?|dollars|ampères"

_REGLES = (
    (re.compile(r"(?<=[A-Za-zÀ-ÿœ])'(?=[A-Za-zÀ-ÿœ«])"), "’"),
    (re.compile(rf"{_ESPACES}*:(?= |$)"), INSECABLE + ":"),
    (re.compile(rf"{_ESPACES}*([;?!])(?= |$|{_ESPACES}?»)"), FINE + r"\1"),
    (re.compile(rf"«{_ESPACES}*"), "«" + INSECABLE),
    (re.compile(rf"{_ESPACES}*»"), INSECABLE + "»"),
    (re.compile(rf"(?<=\d){_ESPACES}(?=\d{{3}}(?!\d))"), FINE),
    (re.compile(rf"(?<=\d){_ESPACES}(?=(?:{_UNITES})(?![\wÀ-ÿ]))"), INSECABLE),
    (re.compile(rf"\bn°{_ESPACES}*"), "n°" + INSECABLE),
)


def corriger(texte: str) -> str:
    """Le même texte, avec les espaces et les apostrophes du français."""
    for motif, remplacement in _REGLES:
        texte = motif.sub(remplacement, texte)
    return texte


def nombre(valeur: float | int | None, decimales: int = 0) -> str:
    """``1842.7`` devient ``1 842,7``, comme on l'écrit en français."""
    if valeur is None:
        return "–"
    texte = f"{abs(valeur):,.{decimales}f}".replace(",", FINE).replace(".", ",")
    nul = not texte.strip("0,")
    return ("−" if valeur < 0 and not nul else "") + texte
