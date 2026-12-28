"""Les calculs, comparés à ce que publient EDM-SA et à des cas calculables de tête."""

import unittest
from dataclasses import replace

from malinergy import Donnees
from malinergy.analysis import bilan, coupures, facture, solaire, sources, villes
from malinergy.datasets import ErreurDeDonnees
from malinergy.typographie import corriger, nombre


class Factures(unittest.TestCase):
    def setUp(self):
        self.d = Donnees()

    def test_les_cas_du_simulateur_d_edm(self):
        cas = self.d["tarifs"].reste["cas_verifies"]
        self.assertGreaterEqual(len(cas), 20)
        for c in cas:
            with self.subTest(**{k: c[k] for k in ("compteur", "ville", "kwh")}):
                f = facture.calculer(self.d, c["compteur"], c["kwh"], c["ville"])
                self.assertEqual(f.total, c["ttc"])
                if c["ht"] is not None:
                    self.assertEqual((f.hors_taxes, f.tva), (c["ht"], c["taxes"]))

    def test_les_lignes_font_le_total(self):
        f = facture.calculer(self.d, "2F 10A", 317)
        self.assertEqual(sum(ligne.hors_taxes + ligne.tva for ligne in f.lignes), f.total)
        self.assertEqual(sum(ligne.quantite for ligne in f.lignes[:-2]), 317)

    def test_consommer_plus_coute_plus(self):
        for ligne in self.d["tarifs"]:
            totaux = [facture.calculer(self.d, ligne["compteur"], kwh).total for kwh in range(0, 600, 25)]
            self.assertEqual(totaux, sorted(set(totaux)), ligne["compteur"])

    def test_sans_consommation_il_reste_les_frais_fixes(self):
        f = facture.calculer(self.d, "2F 5A", 0)
        self.assertEqual(len(f.lignes), 2)
        self.assertGreater(f.total, 0)
        self.assertIsNone(f.prix_moyen)

    def test_une_ville_sans_redevance_connue_est_refusee(self):
        with self.assertRaises(ErreurDeDonnees):
            facture.calculer(self.d, "2F 5A", 100, "Gao")
        with self.assertRaises(ErreurDeDonnees):
            facture.calculer(self.d, "2F 10A", 100, "Paris")

    def test_une_consommation_impossible_est_refusee(self):
        for kwh in (-1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                facture.calculer(self.d, "2F 10A", kwh)


class PrixDe2002(unittest.TestCase):
    def test_les_prix_d_aujourd_hui_sont_ceux_du_simulateur(self):
        d = Donnees()
        for tarif, tranches in d["tarifs"].reste["tranches"].items():
            memes = [r for r in d["tarifs_2002"] if r["tarif"] == tarif]
            self.assertEqual([r["prix_2026_fcfa"] for r in memes], [t["prix"] for t in tranches], tarif)

    def test_les_ecarts_sont_recalcules(self):
        for r in Donnees()["tarifs_2002"]:
            self.assertAlmostEqual(r["ecart_pct"], 100 * (r["prix_2026_fcfa"] / r["prix_2002_fcfa"] - 1), delta=0.05)


class Solaire(unittest.TestCase):
    def setUp(self):
        self.d = Donnees()
        self.h = solaire.hypotheses_du_mali(self.d)

    def test_un_cas_de_tete(self):
        # 1 000 F par W, 1 000 kWh par kWc et par an, dix ans, ni taux ni entretien ni usure.
        h = solaire.Hypotheses(1000, 1000, entretien_pct=0, taux_pct=0, duree_ans=10, vieillissement_pct=0)
        self.assertAlmostEqual(solaire.cout_du_kwh(h), 100)
        self.assertAlmostEqual(solaire.cout_du_kwh(replace(h, entretien_pct=1)), 110)

    def test_les_valeurs_viennent_du_mali(self):
        self.assertAlmostEqual(self.h.cout_wc, 32912 / 50, delta=0.1)
        self.assertEqual(self.h.productible, 1650)

    def test_le_sens_des_hypotheses(self):
        base = solaire.cout_du_kwh(self.h)
        self.assertGreater(solaire.cout_du_kwh(replace(self.h, taux_pct=12)), base)
        self.assertGreater(solaire.cout_du_kwh(replace(self.h, duree_ans=15)), base)
        self.assertLess(solaire.cout_du_kwh(replace(self.h, productible=1900)), base)

    def test_des_hypotheses_impossibles(self):
        for h in (replace(self.h, productible=0), replace(self.h, duree_ans=0), replace(self.h, taux_pct=-1)):
            with self.assertRaises(ValueError):
                solaire.cout_du_kwh(h)


class Bilans(unittest.TestCase):
    def setUp(self):
        self.d = Donnees()

    def test_les_pertes_completent_le_rendement(self):
        self.assertAlmostEqual(bilan.pertes(self.d, 2024)["pct"], 100 - self.d.annee(2024)["rendement_pct"], delta=0.05)

    def test_les_etapes_font_toutes_les_pertes_du_reseau(self):
        etapes = bilan.pertes_par_etape(self.d)
        debut, fin = self.d["bilan_energie"].lignes[0], self.d["bilan_energie"].lignes[-1]
        self.assertAlmostEqual(sum(e["gwh"] for e in etapes), debut["reseau_gwh"] - fin["reseau_gwh"], places=6)

    def test_une_croissance_composee(self):
        taux = bilan.croissance(self.d, "production_gwh", 2004, 2021) / 100
        depart, fin = self.d.annee(2004)["production_gwh"], self.d.annee(2021)["production_gwh"]
        self.assertAlmostEqual(depart * (1 + taux) ** 17, fin, places=6)

    def test_les_coupures_de_tous_les_reseaux(self):
        par_annee = coupures.par_annee(self.d)
        self.assertEqual([r["annee"] for r in par_annee], [2020, 2021, 2022, 2023, 2024])
        self.assertEqual(sum(r["coupures"] for r in par_annee), sum(self.d["interruptions"].colonne("coupures")))
        for r in par_annee:
            self.assertEqual(r["programmees"] + r["sur_defaut"], r["coupures"])

    def test_l_energie_non_fournie_depasse_les_ventes(self):
        self.assertGreater(coupures.non_distribuee(self.d, 2024)["pct_des_ventes"], 100)
        self.assertLess(coupures.non_distribuee(self.d, 2023)["pct_des_ventes"], 100)

    def test_une_ville_sans_production_n_a_pas_de_rendement(self):
        self.assertIsNone(villes.rendement({"production_2024_mwh": 0, "vendu_2024_mwh": 0}))
        self.assertGreater(villes.ensemble(self.d)["villes_solaires"], 0)

    def test_les_verdicts(self):
        verdicts = {r["verdict"] for r in sources.comparer(self.d)}
        self.assertEqual(verdicts, {"d’accord", "proches", "en désaccord"})


class Typographie(unittest.TestCase):
    def test_les_espaces_du_francais(self):
        self.assertEqual(corriger("L'offre : « 1 842 GWh » ?"), "L’offre\u00a0: «\u00a01\u202f842\u00a0GWh\u00a0»\u202f?")

    def test_corriger_deux_fois_ne_change_plus_rien(self):
        for texte in ("Prix: 12 000 FCFA; soit 5 %!", "l'État n° 03", "de 22 h à 5 h", "https://edmsa.ml/a:b"):
            une_fois = corriger(texte)
            self.assertEqual(corriger(une_fois), une_fois)

    def test_les_nombres(self):
        self.assertEqual(nombre(1842.7, 1), "1\u202f842,7")
        self.assertEqual(nombre(-62.3, 1), "−62,3")
        self.assertEqual(nombre(-0.001, 1), "0,0")
        self.assertEqual(nombre(None), "–")


if __name__ == "__main__":
    unittest.main()
