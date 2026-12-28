"""Ce qui sort : les fichiers du site, les CSV, le document et la ligne de commande."""

import contextlib
import csv
import io
import json
import re
import tempfile
import unittest
from pathlib import Path

from malinergy import Donnees, export, reseau
from malinergy.cli import main
from malinergy.datasets import PUBLIES
from malinergy.report import rediger


def executer(*arguments):
    sortie, erreurs = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(sortie), contextlib.redirect_stderr(erreurs):
        code = main(list(arguments))
    return code, sortie.getvalue(), erreurs.getvalue()


class Fichiers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = Donnees()
        cls.produits = export.fichiers(cls.d)

    def test_les_fichiers_du_depot_sont_a_jour(self):
        self.assertEqual(export.verifier(self.d), [], "lancer : python -m malinergy exporter")

    def test_ecrire_puis_verifier(self):
        with tempfile.TemporaryDirectory() as dossier:
            ancien = Path(dossier, "public", "donnees", "ancien.csv")
            ancien.parent.mkdir(parents=True)
            ancien.write_text("vieux", encoding="utf-8")
            self.assertIn("public/donnees/ancien.csv", export.verifier(self.d, dossier))
            export.ecrire(self.d, dossier)
            self.assertFalse(ancien.exists())
            self.assertEqual(export.verifier(self.d, dossier), [])
            Path(dossier, "public", "donnees", "acces.csv").write_text("changé", encoding="utf-8")
            self.assertEqual(export.verifier(self.d, dossier), ["public/donnees/acces.csv"])

    def test_chaque_tableau_a_ses_deux_telechargements(self):
        for nom in PUBLIES:
            self.assertIn(f"public/donnees/{nom}.csv", self.produits)
            self.assertIn(f"public/donnees/{nom}.json", self.produits)

    def test_les_csv_se_relisent(self):
        for nom in PUBLIES:
            texte = self.produits[f"public/donnees/{nom}.csv"]
            self.assertTrue(texte.startswith("\ufeff"), nom)
            lignes = list(csv.reader(io.StringIO(texte[1:]), delimiter=";"))
            self.assertEqual(len(lignes), len(self.d[nom]) + 1, nom)
            self.assertEqual({len(ligne) for ligne in lignes}, {len(lignes[0])}, nom)

    def test_la_virgule_decimale(self):
        self.assertIn("385,67", self.produits["public/donnees/reperes.csv"])

    def test_pas_de_valeur_illisible(self):
        for chemin, contenu in self.produits.items():
            self.assertNotRegex(contenu, r"\bNaN\b|\bnan\b|Infinity|\bNone\b", chemin)


class Reseau(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = reseau.lire()

    def test_les_noms_sont_en_francais(self):
        noms = [x["nom"] for cle in ("postes", "lignes", "centrales", "pannes") for x in self.r[cle]]
        noms += [x["zone"] for x in self.r["postes"]]
        noms += [x[c] for x in self.r["accueil"] for c in ("poste", "limite")]
        for nom in noms:
            self.assertNotRegex(nom, r"Segou|Selingue|Medine|Balingue\b|Felou|External|rental|solar|diesel|border|Coro Coro| on | at ")

    def test_les_lignes_relient_des_postes_connus(self):
        postes = {p["id"] for p in self.r["postes"]}
        for ligne in self.r["lignes"]:
            self.assertLessEqual({ligne["de"], ligne["vers"]}, postes, ligne["nom"])
        for centrale in self.r["centrales"]:
            self.assertIn(centrale["poste"], postes, centrale["nom"])

    def test_les_courbes_partent_de_50_hz(self):
        courbes = dict(self.r["courbes"])
        temps = courbes.pop("temps_s")
        for nom, valeurs in courbes.items():
            self.assertEqual(len(valeurs), len(temps), nom)
            avant = [f for t, f in zip(temps, valeurs, strict=True) if t < 5]
            self.assertEqual(set(avant), {50.0}, nom)

    def test_les_mois_servis_suivent_le_rapport(self):
        for calcule, mesure in zip(self.r["mois_servis"], Donnees()["production_mensuelle"], strict=True):
            self.assertEqual(calcule["mois"], mesure["mois"].lower())
            self.assertAlmostEqual(calcule["thermique_gwh"], mesure["dont_reseau_gwh"] - sum(
                calcule[k] for k in ("hydraulique_gwh", "importations_gwh", "solaire_gwh")), delta=6, msg=calcule["mois"])


class Document(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texte = rediger(Donnees())

    def test_les_tableaux_sont_reguliers(self):
        for bloc in re.findall(r"(?:^\|.*\|\n)+", self.texte, flags=re.M):
            largeurs = {ligne.count("|") for ligne in bloc.splitlines()}
            self.assertEqual(len(largeurs), 1, bloc[:80])

    def test_les_colonnes_de_texte_restent_a_gauche(self):
        self.assertIn("| Centrale | Source |", self.texte)
        entete = self.texte.split("| Centrale | Source |")[1].splitlines()[1]
        self.assertTrue(entete.startswith("|---|---|---:|"), entete)

    def test_chaque_source_est_citee(self):
        for source in Donnees()["sources"]:
            self.assertIn(source["url"], self.texte)


class Commandes(unittest.TestCase):
    def test_valider(self):
        code, sortie, _ = executer("valider")
        self.assertEqual(code, 0)
        self.assertIn("sources", sortie)

    def test_facture(self):
        code, sortie, _ = executer("facture", "2F 10A", "250")
        self.assertEqual(code, 0)
        self.assertIn("34\u202f623", sortie)

    def test_facture_inconnue(self):
        code, _, erreurs = executer("facture", "9F 1A", "250")
        self.assertEqual(code, 2)
        self.assertIn("erreur", erreurs)

    def test_solaire(self):
        code, sortie, _ = executer("solaire", "--taux", "5")
        self.assertEqual(code, 0)
        self.assertIn("coût du kWh solaire", sortie)

    def test_rapport_dans_un_fichier(self):
        with tempfile.TemporaryDirectory() as dossier:
            cible = Path(dossier, "chiffres.md")
            self.assertEqual(executer("rapport", "-o", str(cible))[0], 0)
            self.assertEqual(cible.read_text(encoding="utf-8"), rediger(Donnees()))

    def test_exporter_ailleurs(self):
        with tempfile.TemporaryDirectory() as dossier:
            self.assertEqual(executer("exporter", "--racine", dossier)[0], 0)
            self.assertEqual(executer("exporter", "--verifier", "--racine", dossier)[0], 0)
            json.loads(Path(dossier, "src", "data", "calculs.json").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
