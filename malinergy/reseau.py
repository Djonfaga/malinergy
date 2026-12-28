"""Les résultats du modèle du réseau, traduits et allégés pour le site.

Le modèle écrit ses résultats dans ``simulation/results.json``, en anglais. Ce
module n'en garde que ce que le site montre et leur donne des noms français.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

RESULTATS = Path(__file__).resolve().parent.parent / "simulation" / "results.json"

_MOTS = {
    "Kayes Medine": "Kayes Médine", "Felou": "Félou", "Segou": "Ségou", "Selingue": "Sélingué",
    "Balingue": "Balingué", "Kalabancoro": "Kalaban Coro",
    "Ferkessedougou": "Ferkessédougou", "Guinea border": "frontière guinéenne", "Badala ": "Badalabougou ",
    "Lafiabougou": "Lafia", "External": "hors du Mali", "Safo solar phase 1": "Safo, première phase",
    "Sirakoro battery storage": "Sirakoro, batteries", "2 x 6": "2 × 6",
    " solar": "", "diesel": "gasoil", "Albatros Energy Mali - Kayes": "Kayes, Albatros",
}
_MOIS = ("janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre",
         "octobre", "novembre", "décembre")
EFFETS = {
    "secure": "sans effet", "load lost": "clients coupés",
    "violated": "surcharge ou tension basse", "non-convergent": "pas de solution",
}
_SOURCES = {"hydro": "hydraulique", "thermal": "thermique", "solar": "solaire", "storage": "batterie"}
_CAS = {
    "one engine lost, dry-season peak": "Un moteur s’arrête, soir d’avril",
    "largest power station lost, dry-season peak": "La plus grande centrale thermique s’arrête, soir d’avril",
    "western line lost, dry-season peak": "La ligne de l’ouest tombe, soir d’avril",
    "western line lost, wet-season peak": "La ligne de l’ouest tombe, soir d’octobre",
    "western line lost, midday": "La ligne de l’ouest tombe, midi d’avril",
    "western line lost, midday with 250 MW of solar": "Le même midi, avec 250\u00a0MW de solaire",
    "the same, solar plants help to hold the frequency": "Le même, le solaire garde 10\u00a0% en réserve",
}
_VILLAGE = {
    "diesel only": "Groupe seul",
    "solar and diesel, no battery": "Panneaux et groupe, sans batterie",
    "solar, battery and diesel": "Panneaux, batterie et groupe",
    "solar, battery, diesel sized to peak": "Les mêmes, groupe plus gros",
    "solar heavy, large battery": "Plus de panneaux, grande batterie",
}
_COURBES = {
    "dry_peak_one_engine": "moteur", "dry_peak_western_line": "ligne",
    "high_solar": "ligne_solaire", "high_solar_ffr": "ligne_solaire_reserve",
}


def nommer(nom: str) -> str:
    """``Segou - Koutiala 225 kV`` devient ``Ségou – Koutiala 225 kV``."""
    texte = re.sub(r"^(.+?) rental \((.+)\)$", r"\1, location \2", nom) + " "
    for anglais, francais in _MOTS.items():
        texte = texte.replace(anglais, francais)
    texte = re.sub(r"\bKalaban (?!Coro)", "Kalaban Coro ", texte)
    return re.sub(r"(\d) (k?[VW]|MW)\b", "\\1\u00a0\\2", texte.strip().replace(" - ", " – "))


def _limite(texte: str, noms: dict[str, str]) -> str:
    """Ce qui empêche un poste d'accueillir davantage de solaire."""
    if texte.startswith("none"):
        return "aucune jusqu’à 400\u00a0MW"
    if texte == "no solution":
        return "plus d’état stable au-delà"
    genre, _, cle = texte.partition(" on " if " on " in texte else " at ")
    if genre == "overvoltage":
        mots = cle.removeprefix("BUS_").split("_")
        return f"tension trop haute à {nommer(' '.join(m.capitalize() for m in mots[:-1]))}"
    objet = "transformateur" if cle.startswith("TR_") else "ligne"
    return f"{objet} {noms[cle]}"


def _pour_cent(pu: float | None) -> float | None:
    return None if pu is None else round(100 * pu, 1)


def lire(chemin: Path | str = RESULTATS) -> dict[str, Any]:
    """Tout ce que le site montre du modèle."""
    r = json.loads(Path(chemin).read_text(encoding="utf-8"))
    reseau = r["network"]
    noms = {o["outage"]: nommer(o["name"]) for o in r["outages"]}
    noms |= {ligne["id"]: nommer(ligne["name"]) for ligne in reseau["lines"]}
    cle_du_mois = {i + 1: nom for i, nom in enumerate(_MOIS)}
    manque = r["shortage"]
    traces = r["frequency_traces"]
    return {
        "postes": [
            {"id": s["id"], "nom": nommer(s["name"]), "zone": nommer(s["zone"]), "latitude": s["latitude"],
             "longitude": s["longitude"], "tensions_kv": s["voltages_kv"], "en_service": s["in_service"]}
            for s in reseau["stations"]
        ],
        "lignes": [
            {"id": ligne["id"], "nom": nommer(ligne["name"]), "de": ligne["from"], "vers": ligne["to"],
             "tension_kv": ligne["voltage_kv"], "circuits": ligne["circuits"],
             "longueur_km": ligne["length_km"], "en_service": ligne["in_service"]}
            for ligne in reseau["lines"]
        ],
        "centrales": [
            {"id": p["id"], "nom": nommer(p["name"]), "source_energie": _SOURCES[p["technology"]],
             "puissance_mw": p["capacity_mw"], "poste": p["station"], "en_service": p["in_service"]}
            for p in reseau["plants"]
        ],
        "cas": [
            {"cas": c["case"], "demande_mw": round(c["demand_mw"]), "pertes_pct": c["losses_pct"],
             "tension_min_pct": _pour_cent(c["vm_min_pu"]), "poste": nommer(c["vm_min_name"]),
             "reactif_manquant_mvar": round(c["reactive_shortfall_mvar"])}
            for c in r["cases"]
        ],
        "pannes": [
            {"nom": noms[o["outage"]], "type": "ligne" if o["element"] == "line" else "transformateur",
             "circuits": o["circuits_before"], "effet": EFFETS[o["status"]],
             # Sans solution, le modèle ne dit pas combien de clients restent servis.
             "non_servi_mw": None if o["status"] == "non-convergent" else o["demand_lost_mw"],
             "tension_min_pct": _pour_cent(o["vm_min_pu"]), "charge_max_pct": o["max_loading_pct"]}
            for o in r["outages"]
        ],
        "accueil": [
            {"poste": nommer(h["name"]), "tension_kv": h["vn_kv"], "mw": round(h["hosting_capacity_mw"]),
             "limite": _limite(h["binding_constraint"], noms)}
            for h in r["hosting"]
        ],
        "frequence": [
            {"cas": _CAS[f["scenario"]], "perdu_mw": f["trip_mw"], "chute_hz_s": round(f["rocof_hz_s"], 2),
             "minimum_hz": round(f["nadir_hz"], 2), "coupe_mw": round(f["shed_mw"])}
            for f in r["frequency"]
        ],
        "courbes": {
            "temps_s": [t["time_s"] for t in traces],
            **{francais: [round(t[anglais], 2) for t in traces] for anglais, francais in _COURBES.items()},
        },
        "mois_servis": [
            {"mois": cle_du_mois[m["month"]], "hydraulique_gwh": round(m["hydro"], 1),
             "thermique_gwh": round(m["thermal"], 1), "importations_gwh": round(m["import"], 1),
             "solaire_gwh": round(m["solar"], 1), "non_servi_gwh": round(m["unserved"], 1)}
            for m in r["months_as_burnt"]
        ],
        "manque": {
            "thermique_necessaire_gwh": round(manque["thermal_needed_gwh"]),
            "thermique_produit_gwh": round(manque["thermal_produced_gwh"]),
            "gasoil_millions_litres": round(manque["extra_diesel_million_litres"]),
            "fioul_millions_litres": round(manque["extra_heavy_fuel_million_litres"]),
            "cout_mds": round(manque["extra_running_cost_billion_fcfa"]),
            "ventes_mds": round(manque["extra_sales_billion_fcfa"]),
            "cout_par_kwh_vendu_fcfa": round(manque["running_cost_fcfa_per_kwh_sold"]),
        },
        "kita": [
            {"mois": cle_du_mois[m["month"]], "calcule_gwh": m["model_gwh"], "mesure_gwh": m["measured_gwh"]}
            for m in r["solar_by_month"]
        ],
        "raccordements": [
            {"centrale": nommer(next(p["name"] for p in reseau["plants"] if p["id"] == c["plant"])),
             "puissance_mw": c["plant_mw"], "rapport": round(c["scr"], 1)}
            for c in r["converters"]
        ],
        "village": [
            {"installation": _VILLAGE[v["design"]], "panneaux_kwc": round(v["pv_kw"]),
             "batterie_kwh": round(v["battery_kwh"]), "groupe_kw": round(v["diesel_kw"]),
             "litres_par_kwh": round(v["fuel_per_delivered_kwh"], 2), "solaire_perdu_pct": round(v["pv_curtailed_pct"]),
             "litres_par_an": round(v["fuel_litres"] / 100) * 100}
            for v in r["minigrid"]
        ],
        "eau": {
            "puissance_mw": round(r["water"]["cases"][0]["electrical_power_kw"] / 1000, 1),
            "kwh_par_m3": round(r["water"]["cases"][0]["specific_energy_kwh_m3"], 2),
            "deplacable_mw": round(r["water"]["flexibility"]["reduction_at_system_peak_kw"] / 1000, 1),
        },
        "hydrogene": {
            "gaz_gwh": round(r["hydrogen"]["energy_in_hydrogen_gwh_per_year"]),
            "ligne_gwh": round(r["hydrogen"]["transmission_alternative"]["delivered_gwh_per_year"]),
        },
        "controles": {
            "cas_simscape": r["checks"]["simscape"]["cases"],
            "cas_modelica": r["checks"]["modelica"]["cases"],
            "ecart_modelica_hz": r["checks"]["modelica"]["largest_difference_hz"],
            "compilateur_modelica": r["checks"]["modelica"]["compiler"],
        },
    }
