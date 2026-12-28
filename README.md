# Malinergy

Les chiffres de l'électricité au Mali : production, coût, prix, coupures, projets. Chaque chiffre porte sa source et sa page.

**Le site : https://malinergy.vercel.app**

## Ce que contient le dépôt

| Dossier | Contenu |
| --- | --- |
| `malinergy/data/` | Les données, une table par fichier JSON, avec leurs sources |
| `malinergy/` | Le programme Python qui les contrôle, calcule et exporte (bibliothèque standard seulement) |
| `src/` | Le site, en React. Il lit les mêmes fichiers de données |
| `public/donnees/` | Les tables à télécharger, en CSV et en JSON (écrites par le programme) |
| `docs/chiffres.md` | Tous les chiffres en un document, aussi en [PDF](public/malinergy-chiffres.pdf) |
| `simulation/` | Un modèle du réseau malien, avec six outils : voir [son README](simulation/README.md) |

## Les règles

1. Chaque valeur vient d'un document qui a été ouvert et lu. Sa page est notée.
2. Une valeur inconnue reste vide.
3. Ce qui est calculé est écrit comme tel, sur le site et dans les fichiers.
4. Quand deux sources se contredisent, les deux valeurs sont publiées, et le choix est expliqué.

Le programme refait les additions : les mois doivent donner l'année, les centrales et les villes isolées la production du pays, les charges le coût de revient. Une erreur arrête tout.

## Corriger ou ajouter un chiffre

1. Modifier le fichier dans `malinergy/data/`. Une source nouvelle s'ajoute dans `sources.json`.
2. Contrôler, puis récrire les fichiers qui en dépendent :

```bash
python -m malinergy valider
python -m malinergy exporter
python -m malinergy pdf        # demande : pip install ".[pdf]"
```

Vous avez vu une erreur sans vouloir toucher au code ? [Signalez-la ici](https://github.com/Djonfaga/malinergy/issues), avec la source qui contredit le chiffre.

## Quelques calculs en ligne de commande

```bash
python -m malinergy facture "2F 10A" 150   # une facture basse tension, ligne par ligne
python -m malinergy solaire                # le coût d'un kilowattheure solaire
python -m malinergy rapport                # tous les chiffres, en Markdown
```

## Lancer le site

Il faut Node 22 ou plus récent.

```bash
npm install
npm run dev        # le site, qui suit vos modifications
npm run build      # écrit les 34 pages dans dist/
npm run check      # y cherche les liens morts et les valeurs manquantes
npm run preview    # montre le résultat, avec les en-têtes de sécurité du vrai site
```

Un envoi sur la branche `main` met le site en ligne.

## Tests

```bash
python -m pytest tests     # données, calculs, exports
npm test                   # factures et coûts du site, comparés à ceux de Python
npm run lint -- --fix      # style du code, espaces et apostrophes du français
```

GitHub les lance à chaque proposition de changement.

## Limites

- La source principale est EDM-SA elle-même. Son rapport de 2024 est le dernier paru.
- L'état des projets vient de la presse et des communiqués. Un silence de la presse n'est pas une preuve d'arrêt.
- Le modèle du réseau repose en partie sur des estimations, signalées dans [ses résultats](simulation/RESULTS.md).

## Licence

Données et textes sous CC-BY 4.0. Citer : « Malinergy, <date de consultation> ».
Les positions des lignes et des villes viennent d'OpenStreetMap et gardent sa licence, l'ODbL.

---
© 2026 Malinergy
