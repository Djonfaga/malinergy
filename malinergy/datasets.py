"""Lecture et contrôle des tableaux de ``malinergy/data``.

Un tableau est un fichier JSON : un titre, la source et ses pages, la description
des colonnes, des notes et les lignes. :meth:`Donnees.controler` relit le tout et
dit ce qui ne va pas : colonne oubliée, source inconnue, page qui n'existe pas,
espace manquante. Les additions sont vérifiées dans ``tests/test_datasets.py``.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

from malinergy.typographie import corriger

DOSSIER = Path(__file__).resolve().parent / "data"

#: Les tableaux publiés, par thème, dans l'ordre où le site les présente.
THEMES: dict[str, tuple[str, ...]] = {
    "Production": ("historique", "production_mensuelle", "bilan_energie", "centrales", "soleil"),
    "Villes et clients": ("villes_du_reseau", "villes_isolees", "acces", "interruptions"),
    "Argent": ("tarifs", "tarifs_2002", "charges"),
    "Projets et histoire": ("projets", "centrales_solaires", "chronologie"),
    "Repères et contrôle": ("reperes", "comparaisons", "contradictions", "sources"),
}
PUBLIES = tuple(nom for noms in THEMES.values() for nom in noms)
#: Lus par le site, mais pas présentés comme des tableaux.
AUTRES = ("institutions", "carte")

TYPES_DE_SOURCE = ("officiel", "institution", "presse", "recherche", "encyclopédie", "mesure", "calcul")
#: Nombre de pages des documents dont le numéro de page est cité.
PAGES = {"edm-2024": 158, "loi-cree-2000": 52, "tarifs-2002": 52, "loi-amader-2003": 40}
_CHAMPS_DE_SOURCE = ("source", "source_depuis", "source_a", "source_b")


class ErreurDeDonnees(ValueError):
    """Un tableau est introuvable ou incohérent."""


@dataclass(frozen=True)
class Table:
    """Un tableau et ce qu'il faut savoir pour le lire."""

    cle: str
    titre: str
    lignes: list[dict[str, Any]]
    resume: str | None = None
    source: str | None = None
    pages: str | None = None
    colonnes: list[dict[str, Any]] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    #: Tout ce que le fichier contient en plus, par exemple les tranches de prix.
    reste: dict[str, Any] = field(default_factory=dict)

    def colonne(self, cle: str) -> list[Any]:
        """Les valeurs d'une colonne, de haut en bas."""
        return [ligne[cle] for ligne in self.lignes]

    def ligne(self, **criteres: Any) -> dict[str, Any]:
        """La seule ligne qui répond aux critères, ou une erreur."""
        trouvees = [r for r in self.lignes if all(r.get(k) == v for k, v in criteres.items())]
        if len(trouvees) != 1:
            raise ErreurDeDonnees(f"{self.cle} : {len(trouvees)} lignes pour {criteres}")
        return trouvees[0]

    def __iter__(self) -> Iterator[dict[str, Any]]:
        return iter(self.lignes)

    def __len__(self) -> int:
        return len(self.lignes)


class Donnees:
    """Tous les tableaux d'un dossier."""

    def __init__(self, dossier: Path | str = DOSSIER) -> None:
        self.dossier = Path(dossier)
        self._tables: dict[str, Table] = {}

    def __getitem__(self, nom: str) -> Table:
        if nom not in self._tables:
            contenu = self.brut(nom)
            connus = {"titre", "lignes", "resume", "source", "pages", "colonnes", "notes"}
            self._tables[nom] = Table(
                cle=nom,
                reste={k: v for k, v in contenu.items() if k not in connus},
                **{k: v for k, v in contenu.items() if k in connus},
            )
        return self._tables[nom]

    def brut(self, nom: str) -> dict[str, Any]:
        """Le fichier tel qu'il est écrit."""
        chemin = self.dossier / f"{nom}.json"
        if not chemin.exists():
            raise ErreurDeDonnees(f"tableau inconnu : {nom}")
        try:
            return json.loads(chemin.read_text(encoding="utf-8"))
        except json.JSONDecodeError as erreur:
            raise ErreurDeDonnees(f"{chemin.name} : {erreur}") from erreur

    @property
    def sources(self) -> dict[str, dict[str, Any]]:
        return {s["id"]: s for s in self["sources"]}

    def repere(self, cle: str) -> Any:
        """Une valeur isolée, par exemple ``repere("pointe_2024")``."""
        return self["reperes"].ligne(cle=cle)["valeur"]

    def annee(self, annee: int) -> dict[str, Any]:
        """La ligne de l'historique d'EDM-SA pour une année."""
        return self["historique"].ligne(annee=annee)

    # ------------------------------------------------------------- contrôle

    def controler(self) -> list[str]:
        """La liste des défauts. Vide, tout va bien."""
        defauts: list[str] = []
        for nom in (*PUBLIES, "institutions"):
            contenu = self.brut(nom)
            defauts += [f"{nom} : {d}" for d in _structure(contenu)]
            if nom in PUBLIES and not contenu.get("resume"):
                defauts.append(f"{nom} : « resume » manque")
            defauts += [f"{nom} : {d}" for d in self._citations(contenu)]
            defauts += [f"{nom} : {d}" for d in _textes(contenu)]
        defauts += [f"sources : {d}" for d in self._sources()]
        presents = {f.stem for f in self.dossier.glob("*.json")}
        defauts += [f"{nom} n'est ni publié ni utilisé" for nom in sorted(presents - {*PUBLIES, *AUTRES})]
        return defauts

    def _citations(self, contenu: Any) -> list[str]:
        defauts = []
        for objet in _objets(contenu):
            for champ in _CHAMPS_DE_SOURCE:
                source = objet.get(champ)
                if source is not None and source not in self.sources:
                    defauts.append(f"source inconnue « {source} »")
            for champ, page in (("source", "page"), ("source", "pages"), ("source_a", "page_a")):
                defauts += _pages(objet.get(champ), objet.get(page))
        return defauts

    def _sources(self) -> list[str]:
        defauts = []
        for source in self["sources"]:
            nom = source["id"]
            if source["type"] not in TYPES_DE_SOURCE:
                defauts.append(f"{nom} : type « {source['type']} » inconnu")
            if not source["url"].startswith("https://"):
                defauts.append(f"{nom} : l'adresse doit commencer par https://")
            try:
                consulte = date.fromisoformat(source["consulte"])
            except ValueError:
                defauts.append(f"{nom} : date de consultation illisible")
            else:
                if source["date"] and source["date"] > consulte.isoformat():
                    defauts.append(f"{nom} : consultée avant sa parution")
        return defauts


def _objets(contenu: Any) -> Iterator[dict[str, Any]]:
    if isinstance(contenu, dict):
        yield contenu
        for valeur in contenu.values():
            yield from _objets(valeur)
    elif isinstance(contenu, list):
        for valeur in contenu:
            yield from _objets(valeur)


def _structure(contenu: dict[str, Any]) -> list[str]:
    defauts = [f"« {champ} » manque" for champ in ("titre", "lignes") if not contenu.get(champ)]
    colonnes = contenu.get("colonnes")
    if defauts or not colonnes:
        return defauts
    cles = [c["cle"] for c in colonnes]
    if len(set(cles)) != len(cles):
        defauts.append("deux colonnes portent la même clé")
    chiffres = {c["cle"] for c in colonnes if "decimales" in c}
    vues = set()
    for numero, ligne in enumerate(contenu["lignes"], start=1):
        if list(ligne) != cles:
            defauts.append(f"ligne {numero} : colonnes {sorted(set(ligne) ^ set(cles)) or 'en désordre'}")
        for cle in chiffres & set(ligne):
            valeur = ligne[cle]
            if valeur is not None and (isinstance(valeur, bool) or not isinstance(valeur, (int, float))):
                defauts.append(f"ligne {numero} : « {cle} » n'est pas un nombre")
        empreinte = json.dumps(ligne, ensure_ascii=False)
        if empreinte in vues:
            defauts.append(f"ligne {numero} : déjà présente plus haut")
        vues.add(empreinte)
    return defauts


def _pages(source: str | None, pages: str | None) -> list[str]:
    if not pages or source not in PAGES:
        return []
    numeros = [int(n) for n in re.findall(r"\d+", str(pages))]
    if not re.fullmatch(r"\d+(?:(?:, | à )\d+)*", str(pages)):
        return [f"pages « {pages} » mal écrites"]
    return [f"page {n} au-delà de la fin du document" for n in numeros if not 1 <= n <= PAGES[source]]


def _textes(contenu: Any, chemin: str = "") -> list[str]:
    if isinstance(contenu, dict):
        ignores = {"cle", "id", "url", "compteur", *_CHAMPS_DE_SOURCE}
        return [d for k, v in contenu.items() if k not in ignores for d in _textes(v, k)]
    if isinstance(contenu, list):
        return [d for v in contenu for d in _textes(v, chemin)]
    if isinstance(contenu, str) and corriger(contenu) != contenu:
        return [f"typographie de « {contenu[:60]} » dans {chemin}"]
    return []


def charger(dossier: Path | str = DOSSIER) -> Donnees:
    """Charge les données et refuse de continuer si elles sont fausses."""
    donnees = Donnees(dossier)
    defauts = donnees.controler()
    if defauts:
        raise ErreurDeDonnees("\n".join(defauts))
    return donnees
