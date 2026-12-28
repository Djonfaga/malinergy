"""Les fichiers produits à partir des données : ceux du site et ceux à télécharger.

``python -m malinergy exporter`` les écrit, ``python -m malinergy exporter --verifier``
dit seulement s'ils correspondent encore aux données. Le PDF n'est pas comparé :
son contenu dépend des polices de la machine.
"""

from __future__ import annotations

import csv
import io
import json
from pathlib import Path
from typing import Any

from malinergy import reseau
from malinergy.analysis import bilan, coupures, facture, solaire, sources, villes
from malinergy.datasets import PUBLIES, THEMES, Donnees, Table
from malinergy.report import rediger

RACINE = Path(__file__).resolve().parent.parent
#: Consommations montrées dans les exemples de factures.
EXEMPLES_KWH = (40, 100, 150, 200, 300, 500)


def _arrondir(valeur: Any, decimales: int = 2) -> Any:
    if isinstance(valeur, float):
        arrondi = round(valeur, decimales)
        return int(arrondi) if arrondi == int(arrondi) else arrondi
    if isinstance(valeur, dict):
        return {k: _arrondir(v, decimales) for k, v in valeur.items()}
    if isinstance(valeur, (list, tuple)):
        return [_arrondir(v, decimales) for v in valeur]
    return valeur


def _json(contenu: Any) -> str:
    return json.dumps(contenu, ensure_ascii=False, indent=1) + "\n"


def _serre(contenu: Any) -> str:
    """Le même JSON sans espaces, pour les fichiers que personne ne relit."""
    return json.dumps(contenu, ensure_ascii=False, separators=(",", ":")) + "\n"


def calculs(donnees: Donnees) -> dict[str, Any]:
    """Les grandeurs calculées dont le site a besoin."""
    annees = donnees["historique"].colonne("annee")
    hypotheses = solaire.hypotheses_du_mali(donnees)
    return _arrondir({
        "pertes": [{"annee": a, **bilan.pertes(donnees, a)} for a in annees],
        "pertes_par_etape": bilan.pertes_par_etape(donnees),
        "ecart_prix_cout": [{"annee": a, "fcfa": bilan.ecart_prix_cout(donnees, a)} for a in annees],
        "charges_par_kwh": {str(a): bilan.charges_par_kwh(donnees, a) for a in (2023, 2024)},
        "subvention_par_kwh": {str(a): bilan.subvention_par_kwh(donnees, a) for a in (2023, 2024)},
        "coupures": coupures.par_annee(donnees),
        "non_distribuee": {str(a): coupures.non_distribuee(donnees, a) for a in (2023, 2024)},
        "villes_isolees": villes.ensemble(donnees),
        "solaire": {
            "hypotheses": vars(hypotheses),
            "cout_fcfa": solaire.cout_du_kwh(hypotheses),
            "carburant_fcfa": solaire.carburant_par_kwh(donnees),
        },
        "factures": [
            {"compteur": compteur, "kwh": kwh, "total": f.total, "par_kwh": f.prix_moyen}
            for compteur in ("2F 5A", "2F 10A")
            for kwh in EXEMPLES_KWH
            for f in [facture.calculer(donnees, compteur, kwh)]
        ],
        "comparaisons": sources.comparer(donnees),
    })


def index_des_tableaux(donnees: Donnees) -> list[dict[str, Any]]:
    """Ce que la page « Données » dit de chaque tableau, sans l'ouvrir."""
    return [
        {"cle": nom, "theme": theme, "titre": t.titre, "resume": t.resume, "source": t.source,
         "pages": t.pages, "lignes": len(t), "colonnes": len(t.colonnes) or len(t.lignes[0])}
        for theme, noms in THEMES.items() for nom in noms for t in [donnees[nom]]
    ]


def csv_francais(table: Table) -> str:
    """Un CSV que les tableurs réglés en français ouvrent d'un double-clic.

    Colonnes séparées par des points-virgules, virgule décimale, et la marque
    d'ordre des octets qui leur fait reconnaître les accents.
    """
    colonnes = table.colonnes or [{"cle": k, "titre": k} for k in table.lignes[0]]
    sortie = io.StringIO()
    plume = csv.writer(sortie, delimiter=";", lineterminator="\r\n")
    plume.writerow([c["titre"] + (f" ({c['unite']})" if c.get("unite") else "") for c in colonnes])
    for ligne in table:
        plume.writerow([_cellule(ligne[c["cle"]]) for c in colonnes])
    return "\ufeff" + sortie.getvalue()


def _cellule(valeur: Any) -> str:
    if valeur is None:
        return ""
    return str(valeur).replace(".", ",") if isinstance(valeur, float) else str(valeur)


def fichiers(donnees: Donnees) -> dict[str, str]:
    """Chemin et contenu de chaque fichier produit."""
    modele = reseau.lire()
    # La carte se charge dès l'accueil : elle n'emporte pas les résultats des calculs.
    carte = {cle: modele.pop(cle) for cle in ("postes", "lignes", "centrales")}
    produits = {
        "src/data/calculs.json": _json(calculs(donnees)),
        "src/data/reseau.json": _serre(carte),
        "src/data/modele.json": _serre(modele),
        "src/data/tableaux.json": _json(index_des_tableaux(donnees)),
        "docs/chiffres.md": rediger(donnees),
    }
    for nom in PUBLIES:
        produits[f"public/donnees/{nom}.csv"] = csv_francais(donnees[nom])
        produits[f"public/donnees/{nom}.json"] = _json(donnees.brut(nom))
    return produits


def ecrire(donnees: Donnees, racine: Path | str = RACINE) -> list[str]:
    """Écrit tout et retire les anciens téléchargements qui n'existent plus."""
    racine, produits = Path(racine), fichiers(donnees)
    for chemin, contenu in produits.items():
        cible = racine / chemin
        cible.parent.mkdir(parents=True, exist_ok=True)
        cible.write_bytes(contenu.encode("utf-8"))
    for chemin in _en_trop(racine, produits):
        (racine / chemin).unlink()
    return list(produits)


def verifier(donnees: Donnees, racine: Path | str = RACINE) -> list[str]:
    """Les fichiers qui ne correspondent plus aux données."""
    racine, produits = Path(racine), fichiers(donnees)
    perimes = [
        chemin for chemin, contenu in produits.items()
        if not (racine / chemin).exists() or not _meme_texte((racine / chemin).read_bytes(), contenu)
    ]
    return perimes + _en_trop(racine, produits)


def _meme_texte(octets: bytes, contenu: str) -> bool:
    """Git peut changer les fins de ligne : elles ne comptent pas."""
    return octets.replace(b"\r\n", b"\n") == contenu.encode("utf-8").replace(b"\r\n", b"\n")


def _en_trop(racine: Path, produits: dict[str, str]) -> list[str]:
    presents = (f.relative_to(racine).as_posix() for f in (racine / "public" / "donnees").glob("*.*"))
    return sorted(f for f in presents if f not in produits)
