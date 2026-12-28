"""Pertes, prix et coûts : ce que disent vingt ans de chiffres d'EDM-SA."""

from __future__ import annotations

from malinergy.datasets import Donnees


def pertes(donnees: Donnees, annee: int) -> dict[str, float]:
    """Ce qui se perd entre la centrale et la facture."""
    ligne = donnees.annee(annee)
    perdu = ligne["production_gwh"] - ligne["ventes_gwh"]
    return {"gwh": perdu, "pct": 100 * perdu / ligne["production_gwh"]}


def pertes_par_etape(donnees: Donnees) -> list[dict[str, float | str]]:
    """Le réseau interconnecté en 2024 : où part chaque part de l'énergie."""
    etapes = donnees["bilan_energie"].lignes
    depart = etapes[0]["reseau_gwh"]
    noms = ("consommé par les centrales", "perdu sur les lignes et dans les postes", "perdu ou non facturé en ville")
    return [
        {"etape": nom, "gwh": avant["reseau_gwh"] - apres["reseau_gwh"],
         "pct": 100 * (avant["reseau_gwh"] - apres["reseau_gwh"]) / depart}
        for nom, avant, apres in zip(noms, etapes, etapes[1:], strict=False)
    ]


def ecart_prix_cout(donnees: Donnees, annee: int) -> float:
    """Ce qui manque sur chaque kilowattheure vendu, en FCFA."""
    ligne = donnees.annee(annee)
    return ligne["cout_revient_fcfa"] - ligne["prix_moyen_fcfa"]


def charges_par_kwh(donnees: Donnees, annee: int) -> list[dict[str, float | str]]:
    """Les charges de l'année, divisées par les kilowattheures vendus."""
    ventes = donnees.annee(annee)["ventes_gwh"]
    postes = [
        {"poste": c["poste"], "fcfa": c[f"montant_{annee}_mds"] * 1000 / ventes} for c in donnees["charges"]
    ]
    return sorted(postes, key=lambda p: -p["fcfa"])


def croissance(donnees: Donnees, cle: str, debut: int, fin: int) -> float:
    """Croissance moyenne par an, en pour cent."""
    a, b = donnees.annee(debut)[cle], donnees.annee(fin)[cle]
    return 100 * ((b / a) ** (1 / (fin - debut)) - 1)


def variation(donnees: Donnees, cle: str, debut: int, fin: int) -> float:
    """Écart entre deux années, en pour cent de la première."""
    a, b = donnees.annee(debut)[cle], donnees.annee(fin)[cle]
    return 100 * (b - a) / a


def subvention_par_kwh(donnees: Donnees, annee: int) -> float:
    """L'aide de l'État, par kilowattheure vendu."""
    return donnees.repere(f"subvention_{annee}") * 1000 / donnees.annee(annee)["ventes_gwh"]
