"""Les données : bien formées, sourcées, et cohérentes entre elles.

Les tableaux viennent de pages différentes du même rapport. Leurs additions doivent
donc se retrouver d'un tableau à l'autre : c'est ce qui révèle une faute de frappe.
"""

import csv
import json
import tempfile
import unittest
from pathlib import Path

from malinergy import Donnees, charger
from malinergy.datasets import AUTRES, DOSSIER, PUBLIES, ErreurDeDonnees

OFFICIEL = Path(__file__).resolve().parent.parent / "simulation" / "core" / "data" / "official"


def lire_csv(nom):
    with (OFFICIEL / nom).open(encoding="utf-8") as fichier:
        return list(csv.DictReader(fichier))


class Forme(unittest.TestCase):
    def test_les_donnees_sont_saines(self):
        self.assertEqual(Donnees().controler(), [])

    def test_charger_refuse_des_donnees_fausses(self):
        defauts = {
            "une source inconnue": lambda c: c.update(source="inconnue"),
            "une page qui n'existe pas": lambda c: c.update(pages="159"),
            "un texte à la place d'un nombre": lambda c: c["lignes"][0].update(pointe_mw="beaucoup"),
            "un tableau sans résumé": lambda c: c.pop("resume"),
            "une colonne oubliée": lambda c: c["lignes"][0].pop("clients"),
            "une ligne en double": lambda c: c["lignes"].append(c["lignes"][0]),
            "une espace manquante": lambda c: c.update(titre="Vingt ans: les chiffres"),
        }
        for nom, abimer in defauts.items():
            with self.subTest(nom), tempfile.TemporaryDirectory() as dossier:
                for fichier in DOSSIER.glob("*.json"):
                    contenu = json.loads(fichier.read_text(encoding="utf-8"))
                    if fichier.stem == "historique":
                        abimer(contenu)
                    Path(dossier, fichier.name).write_text(json.dumps(contenu), encoding="utf-8")
                with self.assertRaises(ErreurDeDonnees):
                    charger(dossier)

    def test_chaque_fichier_a_un_role(self):
        self.assertEqual({f.stem for f in DOSSIER.glob("*.json")}, {*PUBLIES, *AUTRES})

    def test_un_tableau_inconnu_est_signale(self):
        with self.assertRaises(ErreurDeDonnees):
            Donnees()["absent"]

    def test_chaque_source_sert(self):
        d = Donnees()
        textes = "".join((DOSSIER / f"{nom}.json").read_text(encoding="utf-8") for nom in (*PUBLIES, *AUTRES) if nom != "sources")
        ailleurs = {"openstreetmap", "simulation"}  # citées par le site, sous la carte et le modèle
        inutiles = {cle for cle in d.sources if f'"{cle}"' not in textes} - ailleurs
        self.assertEqual(inutiles, set())


class Additions(unittest.TestCase):
    """Des totaux imprimés à des pages différentes."""

    def setUp(self):
        self.d = Donnees()

    def test_les_sources_font_la_production_de_chaque_annee(self):
        for annee in self.d["historique"]:
            parts = [annee[k] for k in ("hydraulique_gwh", "thermique_gwh", "importations_gwh", "solaire_gwh")]
            if None not in parts:
                self.assertAlmostEqual(sum(parts), annee["production_gwh"], delta=0.11, msg=annee["annee"])

    def test_les_mois_font_l_annee(self):
        mois = self.d["production_mensuelle"]
        self.assertEqual(len(mois), 12)
        self.assertAlmostEqual(sum(mois.colonne("total_gwh")), self.d.annee(2024)["production_gwh"], delta=0.1)
        for m in mois:
            parts = sum(m[k] for k in ("hydraulique_gwh", "thermique_gwh", "importations_gwh", "solaire_gwh"))
            self.assertAlmostEqual(parts, m["total_gwh"], delta=0.03, msg=m["mois"])

    def test_les_centrales_et_les_villes_isolees_font_le_pays(self):
        reseau = sum(self.d["centrales"].colonne("production_2024_gwh"))
        isolees = sum(self.d["villes_isolees"].colonne("production_2024_mwh")) / 1000
        self.assertAlmostEqual(reseau + isolees, self.d.annee(2024)["production_gwh"], delta=0.1)
        production = self.d["bilan_energie"].lignes[0]
        self.assertAlmostEqual(reseau, production["reseau_gwh"], delta=0.02)
        self.assertAlmostEqual(isolees, production["isoles_gwh"], delta=0.02)

    def test_la_pointe_est_la_somme_des_centrales(self):
        self.assertAlmostEqual(sum(self.d["centrales"].colonne("pointe_2024_mw")), self.d.repere("pointe_2024"), delta=0.02)

    def test_les_clients_du_reseau_et_des_villes_isolees(self):
        clients = sum(self.d["villes_du_reseau"].colonne("clients")) + sum(self.d["villes_isolees"].colonne("clients"))
        self.assertEqual(clients, self.d.annee(2024)["clients"])

    def test_les_ventes_par_ville_font_les_ventes(self):
        for annee in (2023, 2024):
            reseau = sum(v or 0 for v in self.d["villes_du_reseau"].colonne(f"ventes_{annee}_gwh"))
            total = self.d.annee(annee)["ventes_gwh"]
            self.assertLess(reseau, total)
            self.assertGreater(reseau, 0.88 * total)

    def test_le_cout_imprime_est_le_total_des_charges(self):
        for annee, charges in ((2023, "montant_2023_mds"), (2024, "montant_2024_mds")):
            calcule = 1000 * sum(self.d["charges"].colonne(charges)) / self.d.annee(annee)["ventes_gwh"]
            self.assertAlmostEqual(calcule, self.d.annee(annee)["cout_revient_fcfa"], delta=0.5)

    def test_le_bilan_descend_a_chaque_etape(self):
        for colonne in ("reseau_gwh", "isoles_gwh", "total_gwh"):
            valeurs = self.d["bilan_energie"].colonne(colonne)
            self.assertEqual(valeurs, sorted(valeurs, reverse=True))

    def test_le_rendement_suit_les_ventes(self):
        for r in self.d["historique"]:
            ecart = r["rendement_pct"] - 100 * r["ventes_gwh"] / r["production_gwh"]
            # Avant 2018, le taux imprimé dépasse les chiffres de la même page (note du tableau).
            self.assertTrue(-0.15 < ecart < (1.6 if r["annee"] < 2018 else 0.1), (r["annee"], ecart))

    def test_les_interruptions_comptent_leurs_defauts(self):
        for r in self.d["interruptions"]:
            self.assertLessEqual(r["dont_sur_defaut"], r["coupures"])
            self.assertLessEqual(r["duree_defaut_heures"], r["duree_heures"])


class Simulation(unittest.TestCase):
    """Le modèle du réseau a son propre jeu de données : il doit dire la même chose."""

    def setUp(self):
        self.d = Donnees()
        self.chiffres = {r["key"]: r for r in lire_csv("edm_key_figures.csv")}

    def test_production_du_reseau(self):
        for annee in (2023, 2024):
            ici = sum(self.d["centrales"].colonne(f"production_{annee}_gwh"))
            self.assertAlmostEqual(ici, float(self.chiffres["grid_gross_production"][str(annee)]) / 1000, delta=0.03)

    def test_mois_par_mois(self):
        noms = ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec")
        lignes = lire_csv("edm_monthly_2024.csv")
        for nom, mois in zip(noms, self.d["production_mensuelle"], strict=True):
            self.assertAlmostEqual(sum(float(r[nom]) for r in lignes) / 1000, mois["dont_reseau_gwh"], delta=0.03, msg=nom)

    def test_kita(self):
        kita = next(r for r in lire_csv("edm_production_2020_2024.csv") if r["plant"].startswith("KITA"))
        ici = self.d["centrales"].ligne(centrale="Kita, Akuo")
        for annee in (2023, 2024):
            self.assertAlmostEqual(float(kita[f"mwh_{annee}"]) / 1000, ici[f"production_{annee}_gwh"], delta=0.01)


class Lecture(unittest.TestCase):
    def test_ligne_exige_une_seule_reponse(self):
        historique = Donnees()["historique"]
        self.assertEqual(historique.ligne(annee=2024)["clients"], 915282)
        with self.assertRaises(ErreurDeDonnees):
            historique.ligne(annee=1999)

    def test_repere(self):
        self.assertEqual(Donnees().repere("pointe_2024"), 385.67)


if __name__ == "__main__":
    unittest.main()
