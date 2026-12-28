"""Le document « Les chiffres de l'électricité au Mali », en Markdown.

Tout nombre y est lu dans les données ou calculé à partir d'elles : quand les
données changent, le texte suit.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from typing import Any

from malinergy import reseau
from malinergy.analysis import bilan, coupures, solaire, sources, villes
from malinergy.datasets import Donnees
from malinergy.typographie import corriger
from malinergy.typographie import nombre as n


def _tableau(entetes: Iterable[str], lignes: Iterable[Iterable[Any]]) -> str:
    def rangee(cellules: Iterable[Any]) -> str:
        return "| " + " | ".join("–" if c is None else str(c).replace("|", "/") for c in cellules) + " |"

    entetes, lignes = list(entetes), [list(ligne) for ligne in lignes]
    chiffres = [all(_est_un_nombre(ligne[i]) for ligne in lignes) for i in range(len(entetes))]
    separation = "|" + "|".join("---:" if c else "---" for c in chiffres) + "|"
    return "\n".join([rangee(entetes), separation, *(rangee(ligne) for ligne in lignes)])


def _est_un_nombre(cellule: Any) -> bool:
    texte = str("–" if cellule is None else cellule)
    return texte == "–" or re.fullmatch(r"−?[\d\s,]+%?", texte) is not None


def _puces(phrases: Iterable[str]) -> str:
    return "\n".join(f"- {phrase}" for phrase in phrases)


def rediger(donnees: Donnees) -> str:
    """Le document complet."""
    d = donnees
    modele = reseau.lire()
    parties = [
        _introduction(d), _essentiel(d, modele), _production(d), _pertes(d), _prix(d), _comptes(d),
        _coupures(d), _centrales(d), _solaire(d), _villes(d), _projets(d), _modele(modele),
        _contradictions(d), _sources(d),
    ]
    return corriger("\n\n".join(parties)) + "\n"


def _introduction(d: Donnees) -> str:
    consulte = max(s["consulte"] for s in d["sources"])
    jour = f"{int(consulte[8:])} décembre {consulte[:4]}" if consulte[5:7] == "12" else consulte
    return f"""# Les chiffres de l'électricité au Mali

Ce document réunit les données publiées par Malinergy, un projet indépendant qui n'est lié ni à EDM-SA ni à l'État. Les chiffres officiels s'arrêtent à la fin de 2024 : le rapport annuel d'EDM-SA pour 2025 n'est pas paru. Les nouvelles des projets vont jusqu'au {jour}. Les numéros de page renvoient au rapport annuel 2024 d'EDM-SA, sauf mention contraire."""


def _essentiel(d: Donnees, modele: dict) -> str:
    a, b = d.annee(2023), d.annee(2024)
    manque = coupures.non_distribuee(d, 2024)
    m = modele["manque"]
    return "## L'essentiel\n\n" + _puces([
        f"En 2024, EDM-SA a produit et acheté {n(b['production_gwh'])} GWh, "
        f"{n(-bilan.variation(d, 'production_gwh', 2023, 2024))} % de moins qu'en 2023 (p. 12).",
        f"{n(manque['gwh'])} GWh demandés n'ont pas été fournis : plus que tout ce qui a été vendu, {n(b['ventes_gwh'])} GWh (p. 46).",
        f"Un kilowattheure coûte {n(b['cout_revient_fcfa'])} FCFA et se vend {n(b['prix_moyen_fcfa'])} (p. 13). "
        f"En vingt ans, le prix a augmenté de {n(bilan.variation(d, 'prix_moyen_fcfa', 2004, 2024))} %, le coût de {n(bilan.variation(d, 'cout_revient_fcfa', 2004, 2024))} %.",
        f"Les machines suffisaient, le carburant non : {n(d.repere('combustible_2024'))} millions de litres brûlés, contre {n(d.repere('combustible_2023'))} en 2023 (p. 38).",
        f"Servir toute la demande aurait coûté {m['cout_mds']} milliards de FCFA de plus et rapporté {m['ventes_mds']} milliards : c'est un calcul de notre modèle, pas une mesure.",
        f"Une seule grande centrale solaire tourne, celle de Kita : {n(d['centrales'].ligne(centrale='Kita, Akuo')['production_2024_gwh'], 1)} GWh en 2024 (p. 33).",
        f"Le résultat reste une perte : {n(-a['resultat_net_mds'])} milliards en 2023, {n(-b['resultat_net_mds'])} milliards en 2024, malgré {n(d.repere('subvention_2024'))} milliards de subvention (p. 13, 70).",
    ])


def _production(d: Donnees) -> str:
    lignes = [
        [r["annee"], n(r["hydraulique_gwh"]), n(r["thermique_gwh"]), n(r["importations_gwh"]), n(r["solaire_gwh"]), n(r["production_gwh"]), n(r["pointe_mw"])]
        for r in d["historique"] if r["annee"] >= 2020
    ]
    croissance = bilan.croissance(d, "production_gwh", 2004, 2021)
    return f"""## Ce que le pays produit

De 2004 à 2021, la production a grandi de {n(croissance)} % par an en moyenne. Elle plafonne ensuite, puis s'effondre en 2024. Presque tout le recul vient du thermique et des importations ; les barrages ont donné autant qu'en 2023.

{_tableau(["Année", "Hydraulique (GWh)", "Thermique (GWh)", "Importations (GWh)", "Solaire (GWh)", "Total (GWh)", "Pointe du réseau (MW)"], lignes)}

Source : EDM-SA, p. 12."""


def _pertes(d: Donnees) -> str:
    perdu = bilan.pertes(d, 2024)
    etapes = bilan.pertes_par_etape(d)
    lignes = [[e["etape"].capitalize(), n(e["gwh"]), n(e["pct"], 1)] for e in etapes]
    return f"""## De la centrale au compteur

Sur 100 kilowattheures produits ou achetés en 2024, {n(perdu['pct'])} n'ont pas été facturés. En 2004, c'était {n(bilan.pertes(d, 2004)['pct'])}. Sur le réseau interconnecté, l'énergie disparaît en trois endroits.

{_tableau(["Réseau interconnecté, 2024", "GWh", "Part de la production (%)"], lignes)}

Source : EDM-SA, p. 86 et 87."""


def _prix(d: Donnees) -> str:
    lignes = [
        [r["annee"], n(r["prix_moyen_fcfa"], 1), n(r["cout_revient_fcfa"], 1), n(r["cout_revient_fcfa"] - r["prix_moyen_fcfa"], 1)]
        for r in d["historique"] if r["annee"] in (2004, 2009, 2014, 2018, 2019, 2020, 2021, 2022, 2023, 2024)
    ]
    postes = bilan.charges_par_kwh(d, 2024)
    return f"""## Ce que coûte un kilowattheure

Le prix moyen n'a presque pas bougé depuis 2004. Le coût, lui, s'en est écarté à partir de 2019, quand le carburant a pris plus de place dans la production.

{_tableau(["Année", "Prix moyen (FCFA/kWh)", "Coût de revient (FCFA/kWh)", "Écart (FCFA/kWh)"], lignes)}

Source : EDM-SA, p. 13, 148 et 149. En divisant les charges de 2024 par les ventes, on voit où va l'argent.

{_tableau(["Poste", "FCFA par kWh vendu"], [[p["poste"], n(p["fcfa"], 1)] for p in postes])}

Source : EDM-SA, p. 72 à 76, calcul de Malinergy."""


def _comptes(d: Donnees) -> str:
    cles = ("produits_2024", "subvention_2024", "capitaux_propres_2024", "dettes_financieres_2024", "dettes_fournisseurs_2024", "dettes_fiscales_2024")
    lignes = [[r["titre"], n(r["valeur"], 1), r["page"]] for c in cles for r in [d["reperes"].ligne(cle=c)]]
    return f"""## Les comptes d'EDM-SA

La société doit plus qu'elle ne possède : ses capitaux propres sont négatifs. L'aide de l'État a représenté {n(bilan.subvention_par_kwh(d, 2024))} FCFA par kilowattheure vendu en 2024.

{_tableau(["Fin 2024", "Milliards de FCFA", "Page"], lignes)}"""


def _coupures(d: Donnees) -> str:
    lignes = [[r["annee"], n(r["coupures"]), n(r["sur_defaut"]), n(r["programmees"]), n(r["duree_heures"])] for r in coupures.par_annee(d)]
    m23, m24 = coupures.non_distribuee(d, 2023), coupures.non_distribuee(d, 2024)
    return f"""## Les coupures

L'énergie demandée et non fournie est passée de {n(m23['gwh'])} GWh en 2023 à {n(m24['gwh'])} GWh en 2024, soit {n(m24['pct_des_ventes'])} % des ventes. Le contrat de concession en tolère {n(d.repere('non_distribuee_contrat'), 1)} %. Pendant le rationnement, les clients recevaient moins de six heures de courant par jour (p. 18).

{_tableau(["Année", "Interruptions", "Dont sur défaut", "Dont programmées", "Durée cumulée (h)"], lignes)}

Source : EDM-SA, p. 109 à 114. Une interruption est comptée par ligne ; la durée additionne toutes les lignes."""


def _centrales(d: Donnees) -> str:
    lignes = [
        [r["centrale"], r["source_energie"], n(r["puissance_mw"], 1), n(r["production_2023_gwh"], 1), n(r["production_2024_gwh"], 1), n(r["pointe_2024_mw"], 1)]
        for r in d["centrales"]
    ]
    return f"""## Les centrales du réseau

{_tableau(["Centrale", "Source", "Puissance (MW)", "2023 (GWh)", "2024 (GWh)", "Pointe du 3 février 2024 (MW)"], lignes)}

{_puces(d["centrales"].notes)}

Source : EDM-SA, p. {d["centrales"].pages}."""


def _solaire(d: Donnees) -> str:
    h = solaire.hypotheses_du_mali(d)
    lignes = [[r["centrale"], r["puissance_mwc"], r["stockage_mwh"], r["etat"], r["detail"]] for r in d["centrales_solaires"]]
    return f"""## Les centrales solaires

{_tableau(["Centrale", "MWc", "Batteries (MWh)", "État", "Où en est-on"], lignes)}

Au prix du contrat de Safo ({n(h.cout_wc)} FCFA par watt-crête, batteries comprises) et avec la production mesurée à Kita ({n(h.productible)} kWh par kWc et par an), un kilowattheure solaire revient à {n(solaire.cout_du_kwh(h))} FCFA. Le seul carburant d'un kilowattheure thermique en a coûté {n(solaire.carburant_par_kwh(d))} en 2024. Le calcul suppose un taux de {n(h.taux_pct)} %, {h.duree_ans} ans de vie, {n(h.entretien_pct, 1)} % d'entretien et {n(h.vieillissement_pct, 1)} % de vieillissement par an. Il ne dit rien du soir : à la pointe de 22 h, une centrale sans batterie ne donne rien."""


def _villes(d: Donnees) -> str:
    e = villes.ensemble(d)
    lignes = [
        [r["ville"], r["alimentation"], n(r["production_2023_mwh"]), n(r["production_2024_mwh"]), n(villes.rendement(r)), n(r["clients"])]
        for r in d["villes_isolees"]
    ]
    return f"""## Les villes hors du réseau

Trente-trois centres vivent sans ligne qui les relie au reste du pays. Ils comptent {n(e['clients'])} clients et ont produit {n(e['production_2024_mwh'] / 1000)} GWh en 2024. Trois kilowattheures sur quatre sont facturés.

{_tableau(["Ville", "Alimentation", "2023 (MWh)", "2024 (MWh)", "Vendu (%)", "Clients"], lignes)}

{_puces(d["villes_isolees"].notes)}

Source : EDM-SA, p. {d["villes_isolees"].pages}."""


def _projets(d: Donnees) -> str:
    lignes = [
        [r["projet"], r["contenu"], None if r["avancement_fin_2024_pct"] is None else f"{n(r['avancement_fin_2024_pct'], 1)} %", r["depuis"] or r["precision"]]
        for r in d["projets"]
    ]
    return f"""## Les grands projets

{_tableau(["Projet", "Contenu", "Fin 2024", "Depuis, ou précision"], lignes)}

Source : EDM-SA, p. 47 et 48, pour l'avancement ; les nouvelles viennent des articles cités à la fin."""


def _modele(m: dict) -> str:
    pannes = m["pannes"]
    pire = max((p for p in pannes if p["type"] == "ligne"), key=lambda p: p["non_servi_mw"] or 0)
    sans_effet = sum(1 for p in pannes if p["effet"] == "sans effet")
    lignes = [[f["cas"], n(f["perdu_mw"], 1), n(f["chute_hz_s"], 2), n(f["minimum_hz"], 2), f["coupe_mw"]] for f in m["frequence"]]
    return f"""## Ce que calcule le modèle du réseau

Le dossier `simulation` contient un modèle du réseau malien. Ses résultats sont calculés, pas mesurés : le réseau est relevé sur OpenStreetMap et complété par des estimations là où rien n'est publié.

- Si la ligne {pire["nom"]} tombe un soir d'avril, {n(pire["non_servi_mw"])} MW ne peuvent plus être servis.
- Sur {len(pannes)} pannes simples étudiées, {sans_effet} passent sans effet.
- Le poste de Kodialani peut accueillir environ {next(a["mw"] for a in m["accueil"] if a["poste"].startswith("Bamako Kodialani 225"))} MW de solaire, Sikasso {next(a["mw"] for a in m["accueil"] if a["poste"].startswith("Sikasso 225"))} MW en 225 kV.

{_tableau(["Panne", "Puissance perdue (MW)", "Chute (Hz/s)", "Minimum (Hz)", "Clients coupés (MW)"], lignes)}"""


def _contradictions(d: Donnees) -> str:
    croisees = [
        [r["grandeur"], r["annee"], r["unite"], n(r["valeur_a"], 1), n(r["valeur_b"], 1), r["verdict"]]
        for r in sources.comparer(d)
    ]
    internes = [[r["sujet"], f"{r['premiere']} (p. {r['page_1']})", f"{r['seconde']} (p. {r['page_2']})", r["retenu"]] for r in d["contradictions"]]
    return f"""## Là où les sources se contredisent

La même grandeur, lue chez EDM-SA ou la Banque mondiale d'abord, dans une autre publication ensuite :

{_tableau(["Grandeur", "Année", "Unité", "Première", "Seconde", "Verdict"], croisees)}

Le rapport annuel se contredit aussi lui-même :

{_tableau(["Sujet", "Une page dit", "Une autre dit", "Retenu ici"], internes)}"""


def _sources(d: Donnees) -> str:
    return "## Sources\n\n" + _puces(
        f"{s['editeur']}, « {s['titre']} »{', ' + s['date'][:4] if s['date'] else ''}. [{s['url'].split('/')[2]}]({s['url']})"
        for s in d["sources"]
    )
