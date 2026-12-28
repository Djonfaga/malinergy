"""La ligne de commande.

    python -m malinergy valider                 les données sont-elles saines ?
    python -m malinergy exporter                écrit les fichiers du site
    python -m malinergy exporter --verifier     dit s'ils sont à jour
    python -m malinergy facture "2F 10A" 250    la facture d'un mois
    python -m malinergy solaire --taux 5        le coût d'un kilowattheure solaire
    python -m malinergy rapport                 le document, en Markdown
    python -m malinergy pdf                     le même, à imprimer
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import replace
from pathlib import Path

from malinergy import __version__, export
from malinergy.analysis import facture, solaire
from malinergy.datasets import Donnees, ErreurDeDonnees
from malinergy.report import rediger
from malinergy.typographie import nombre

PDF = export.RACINE / "public" / "malinergy-chiffres.pdf"


def _valider(donnees: Donnees, _: argparse.Namespace) -> int:
    defauts = donnees.controler()
    for defaut in defauts:
        print(defaut, file=sys.stderr)
    if not defauts:
        print(f"{len(donnees['sources'])} sources, toutes les données sont saines.")
    return 1 if defauts else 0


def _exporter(donnees: Donnees, args: argparse.Namespace) -> int:
    if not args.verifier:
        print(f"{len(export.ecrire(donnees, args.racine))} fichiers écrits.")
        return 0
    perimes = export.verifier(donnees, args.racine)
    if perimes:
        print("À refaire avec « python -m malinergy exporter » :", *perimes, sep="\n  ", file=sys.stderr)
        return 1
    print("Les fichiers du site correspondent aux données.")
    return 0


def _facture(donnees: Donnees, args: argparse.Namespace) -> int:
    f = facture.calculer(donnees, args.compteur, args.kwh, args.ville)
    for ligne in f.lignes:
        print(f"{ligne.titre:<24}{nombre(ligne.hors_taxes):>10} FCFA")
    print(f"{'TVA':<24}{nombre(f.tva):>10} FCFA")
    print(f"{'total':<24}{nombre(f.total):>10} FCFA")
    if f.prix_moyen is not None:
        print(f"{'soit par kWh':<24}{nombre(f.prix_moyen, 1):>10} FCFA")
    return 0


def _solaire(donnees: Donnees, args: argparse.Namespace) -> int:
    choix = {
        "cout_wc": args.cout, "productible": args.productible, "taux_pct": args.taux,
        "duree_ans": args.duree, "entretien_pct": args.entretien, "vieillissement_pct": args.vieillissement,
    }
    h = replace(solaire.hypotheses_du_mali(donnees), **{k: v for k, v in choix.items() if v is not None})
    for nom, valeur in vars(h).items():
        print(f"{nom:<22}{nombre(valeur, 1):>9}")
    print(f"{'coût du kWh solaire':<22}{nombre(solaire.cout_du_kwh(h), 1):>9} FCFA")
    print(f"{'carburant du kWh':<22}{nombre(solaire.carburant_par_kwh(donnees), 1):>9} FCFA, en 2024")
    return 0


def _rapport(donnees: Donnees, args: argparse.Namespace) -> int:
    texte = rediger(donnees)
    if args.sortie:
        Path(args.sortie).write_text(texte, encoding="utf-8", newline="\n")
        print(args.sortie)
    else:
        print(texte, end="")
    return 0


def _pdf(donnees: Donnees, args: argparse.Namespace) -> int:
    from malinergy import pdf

    try:
        print(pdf.build(rediger(donnees), args.sortie))
    except pdf.PdfUnavailable as erreur:
        print(erreur, file=sys.stderr)
        return 1
    return 0


def analyseur() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="malinergy", description="Les chiffres de l'électricité au Mali.")
    parser.add_argument("--version", action="version", version=__version__)
    commandes = parser.add_subparsers(dest="commande", required=True)

    commandes.add_parser("valider", help="contrôle les données").set_defaults(fonction=_valider)

    p = commandes.add_parser("exporter", help="écrit les fichiers du site")
    p.add_argument("--verifier", action="store_true", help="dit seulement s'ils sont à jour")
    p.add_argument("--racine", default=export.RACINE, help=argparse.SUPPRESS)
    p.set_defaults(fonction=_exporter)

    p = commandes.add_parser("facture", help="calcule la facture d'un mois")
    p.add_argument("compteur", help="par exemple « 2F 10A »")
    p.add_argument("kwh", type=float, help="consommation du mois")
    p.add_argument("--ville", default="Bamako")
    p.set_defaults(fonction=_facture)

    p = commandes.add_parser("solaire", help="calcule le coût d'un kilowattheure solaire")
    p.add_argument("--cout", type=float, help="FCFA par watt-crête")
    p.add_argument("--productible", type=float, help="kWh par kWc et par an")
    p.add_argument("--taux", type=float, help="taux d'actualisation, en %%")
    p.add_argument("--duree", type=int, help="durée de vie, en années")
    p.add_argument("--entretien", type=float, help="entretien par an, en %% du chantier")
    p.add_argument("--vieillissement", type=float, help="baisse de production par an, en %%")
    p.set_defaults(fonction=_solaire)

    p = commandes.add_parser("rapport", help="écrit le document en Markdown")
    p.add_argument("-o", "--sortie")
    p.set_defaults(fonction=_rapport)

    p = commandes.add_parser("pdf", help="écrit le document en PDF")
    p.add_argument("-o", "--sortie", default=PDF)
    p.set_defaults(fonction=_pdf)
    return parser


def main(argv: list[str] | None = None) -> int:
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8")
    args = analyseur().parse_args(argv)
    try:
        return args.fonction(Donnees(), args)
    except (ErreurDeDonnees, ValueError) as erreur:
        print(f"erreur : {erreur}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
