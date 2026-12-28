"""Les villes hors du réseau : ce qu'elles produisent, vendent et brûlent."""

from __future__ import annotations

from malinergy.datasets import Donnees


def ensemble(donnees: Donnees) -> dict[str, float]:
    """Les totaux des centres isolés en 2024."""
    lignes = donnees["villes_isolees"].lignes
    total = {
        cle: sum(r[cle] for r in lignes)
        for cle in ("production_2023_mwh", "production_2024_mwh", "vendu_2024_mwh", "groupes_kw", "solaire_kwc", "clients")
    }
    total["rendement_pct"] = 100 * total["vendu_2024_mwh"] / total["production_2024_mwh"]
    total["kwh_par_client_et_mois"] = 1000 * total["vendu_2024_mwh"] / total["clients"] / 12
    total["villes_solaires"] = sum(1 for r in lignes if r["solaire_kwc"])
    return total


def rendement(ligne: dict) -> float | None:
    """Part de la production qui est vendue, ou rien si la ville n'a rien produit."""
    produit = ligne["production_2024_mwh"]
    return 100 * ligne["vendu_2024_mwh"] / produit if produit else None
