"""Combien coûte une consommation donnée, au tarif d'EDM-SA ?

Le calcul suit le simulateur officiel de la société et redonne, au franc près, ses
vingt-deux cas relevés un par un (``cas_verifies`` dans ``tarifs.json``) : la TVA
est arrondie ligne par ligne, la redevance d'éclairage public n'en porte pas.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from malinergy.datasets import Donnees, ErreurDeDonnees


@dataclass(frozen=True)
class Ligne:
    """Une ligne de la facture : une tranche, la location ou l'éclairage."""

    titre: str
    quantite: float
    prix: float
    hors_taxes: int
    tva: int


@dataclass(frozen=True)
class Facture:
    compteur: str
    ville: str
    kwh: float
    lignes: tuple[Ligne, ...]

    @property
    def hors_taxes(self) -> int:
        return sum(ligne.hors_taxes for ligne in self.lignes)

    @property
    def tva(self) -> int:
        return sum(ligne.tva for ligne in self.lignes)

    @property
    def total(self) -> int:
        return self.hors_taxes + self.tva

    @property
    def prix_moyen(self) -> float | None:
        """Ce que coûte un kilowattheure, tout compris."""
        return self.total / self.kwh if self.kwh else None


def _arrondi(valeur: Decimal) -> int:
    return int(valeur.quantize(Decimal(1), rounding=ROUND_HALF_UP))


def calculer(donnees: Donnees, compteur: str, kwh: float, ville: str = "Bamako") -> Facture:
    """La facture d'un mois."""
    if not 0 <= kwh < 1_000_000:
        raise ValueError(f"consommation impossible : {kwh} kWh")
    tarifs = donnees["tarifs"]
    ligne = tarifs.ligne(compteur=compteur)
    taux = Decimal(tarifs.reste["tva_pct"]) / 100

    def poste(titre: str, quantite: float, prix: float, taxe: bool) -> Ligne:
        montant = Decimal(str(quantite)) * Decimal(str(prix))
        return Ligne(titre, quantite, prix, _arrondi(montant), _arrondi(montant * taux) if taxe else 0)

    lignes, plancher = [], 0
    for tranche in tarifs.reste["tranches"][ligne["tarif"]]:
        plafond = tranche["jusqua_kwh"]
        quantite = max(0, min(kwh, plafond if plafond is not None else kwh) - plancher)
        if quantite:
            titre = f"de {plancher + 1} à {plafond} kWh" if plafond else f"au-delà de {plancher} kWh"
            lignes.append(poste(titre, quantite, tranche["prix"], tranche["tva"]))
        plancher = plafond or plancher
    lignes.append(poste("location du compteur", 1, ligne["location_fcfa"], True))
    lignes.append(poste("éclairage public", 1, _eclairage(donnees, ligne, ville), False))
    return Facture(compteur, ville, kwh, tuple(lignes))


def _eclairage(donnees: Donnees, ligne: dict, ville: str) -> int:
    if ville == "Bamako":
        return ligne["eclairage_fcfa"]
    ailleurs = donnees["tarifs"].reste["eclairage_autres_villes"]
    if ligne["compteur"] != ailleurs["compteur"] or ville not in ailleurs["prix"]:
        connues = ", ".join(ailleurs["prix"])
        raise ErreurDeDonnees(
            f"redevance d'éclairage inconnue pour {ville} et le compteur {ligne['compteur']} ; "
            f"connue pour {ailleurs['compteur']} à {connues}"
        )
    return ailleurs["prix"][ville]
