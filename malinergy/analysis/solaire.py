"""Que coûte un kilowattheure solaire, tout compris ?

Le coût actualisé rapporte ce que la centrale coûte pendant sa vie à ce qu'elle
produit pendant la même durée. Le prix du chantier et la production viennent de
centrales maliennes. Le taux, l'entretien, la durée et le vieillissement sont des
hypothèses : le site laisse le lecteur les changer.
"""

from __future__ import annotations

from dataclasses import dataclass

from malinergy.datasets import Donnees


@dataclass(frozen=True)
class Hypotheses:
    """``cout_wc`` en FCFA par watt-crête, ``productible`` en kWh par kWc et par an."""

    cout_wc: float
    productible: float
    entretien_pct: float = 1.5
    taux_pct: float = 8.0
    duree_ans: int = 25
    vieillissement_pct: float = 0.5


def hypotheses_du_mali(donnees: Donnees) -> Hypotheses:
    """Le prix du contrat de Safo et la production mesurée à Kita en 2024."""
    safo = donnees["centrales_solaires"].ligne(centrale="Safo, première phase")
    kita = donnees["centrales"].ligne(centrale="Kita, Akuo")
    return Hypotheses(
        cout_wc=round(safo["cout_mds_fcfa"] * 1000 / safo["puissance_mwc"], 1),
        productible=round(kita["production_2024_gwh"] * 1000 / kita["puissance_mw"]),
    )


def cout_du_kwh(h: Hypotheses) -> float:
    """Coût actualisé en FCFA par kilowattheure."""
    if h.cout_wc < 0 or h.productible <= 0 or h.duree_ans < 1 or h.taux_pct < 0:
        raise ValueError(f"hypothèses impossibles : {h}")
    chantier = h.cout_wc * 1000  # par kWc
    taux, baisse = h.taux_pct / 100, h.vieillissement_pct / 100
    depenses, energie = chantier, 0.0
    for an in range(1, h.duree_ans + 1):
        facteur = (1 + taux) ** -an
        depenses += chantier * h.entretien_pct / 100 * facteur
        energie += h.productible * (1 - baisse) ** (an - 1) * facteur
    return depenses / energie


def carburant_par_kwh(donnees: Donnees, annee: int = 2024) -> float:
    """Le carburant brûlé pour un kilowattheure thermique, en FCFA."""
    thermique = donnees.annee(annee)["thermique_gwh"]
    # Kadiolo et Zégoua sont servies depuis la Côte d'Ivoire et comptées ici par le rapport.
    achete = donnees["villes_isolees"].ligne(ville="Kadiolo et Zégoua")[f"production_{annee}_mwh"] / 1000
    return donnees.repere(f"achat_combustible_{annee}") * 1000 / (thermique - achete)
