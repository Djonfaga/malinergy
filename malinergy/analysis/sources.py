"""Quand deux publications donnent la même grandeur, disent-elles la même chose ?"""

from __future__ import annotations

from malinergy.datasets import Donnees

#: Écarts, en pour cent, jusqu'où deux valeurs sont dites égales ou proches.
EGALES, PROCHES = 1.5, 10.0


def comparer(donnees: Donnees) -> list[dict]:
    """Chaque paire de valeurs avec son écart et un verdict."""
    resultats = []
    for r in donnees["comparaisons"]:
        a, b = r["valeur_a"], r["valeur_b"]
        ecart = 100 * abs(a - b) / abs(a)
        verdict = "d’accord" if ecart <= EGALES else "proches" if ecart <= PROCHES else "en désaccord"
        resultats.append({**r, "ecart_pct": ecart, "verdict": verdict})
    return resultats
