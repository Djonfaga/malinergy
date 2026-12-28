"""Les coupures : combien, sur quelles lignes, et combien d'énergie n'est pas arrivée."""

from __future__ import annotations

from malinergy.datasets import Donnees


def par_annee(donnees: Donnees) -> list[dict[str, float]]:
    """Les interruptions de tous les réseaux, année par année."""
    lignes: dict[int, dict[str, float]] = {}
    for r in donnees["interruptions"]:
        somme = lignes.setdefault(r["annee"], {"annee": r["annee"], "coupures": 0, "duree_heures": 0.0, "sur_defaut": 0})
        somme["coupures"] += r["coupures"]
        somme["duree_heures"] += r["duree_heures"]
        somme["sur_defaut"] += r["dont_sur_defaut"]
    return [{**r, "programmees": r["coupures"] - r["sur_defaut"]} for r in lignes.values()]


def duree_moyenne(donnees: Donnees, reseau: str, annee: int) -> float:
    """Durée moyenne d'une interruption, en minutes."""
    r = donnees["interruptions"].ligne(reseau=reseau, annee=annee)
    return 60 * r["duree_heures"] / r["coupures"]


def non_distribuee(donnees: Donnees, annee: int) -> dict[str, float]:
    """L'énergie demandée et non fournie, comparée aux ventes et à la tolérance."""
    gwh, ventes = donnees.repere(f"non_distribuee_{annee}"), donnees.annee(annee)["ventes_gwh"]
    tolere = donnees.repere("non_distribuee_contrat")
    return {"gwh": gwh, "pct_des_ventes": 100 * gwh / ventes, "fois_la_tolerance": 100 * gwh / ventes / tolere}
