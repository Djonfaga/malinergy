// Les analyses, de la première à lire à la plus technique.
export const analyses = [
  {
    slug: 'carburant',
    title: 'Ce qui a manqué en 2024, c’est le carburant',
    summary: 'Les barrages ont tourné comme l’année d’avant et les moteurs étaient en place. EDM-SA n’avait plus de quoi les alimenter.',
    module: 'src/analyses/Fuel.jsx',
    load: () => import('./Fuel.jsx'),
  },
  {
    slug: 'prix-et-cout',
    title: '100 francs encaissés, 198 dépensés',
    summary: 'En vingt ans, le prix du kilowattheure a pris 16 %, son coût 69 %. Qui paie la différence ?',
    module: 'src/analyses/PriceAndCost.jsx',
    load: () => import('./PriceAndCost.jsx'),
  },
  {
    slug: 'facture',
    title: 'Lire sa facture EDM, ligne par ligne',
    summary: 'Tranches, compteur social, location, éclairage public, TVA : ce que vous payez vraiment, et pourquoi.',
    module: 'src/analyses/Bill.jsx',
    load: () => import('./Bill.jsx'),
  },
  {
    slug: 'centrales-solaires',
    title: 'Six centrales solaires, une seule qui tourne',
    summary: 'Le soleil revient moins cher que le fioul. Il ne remplace pourtant ni les moteurs du soir, ni les lignes.',
    module: 'src/analyses/SolarPlants.jsx',
    load: () => import('./SolarPlants.jsx'),
  },
  {
    slug: 'villes-isolees',
    title: 'Trente-trois villes hors du réseau',
    summary: 'De Mopti à Kidal, elles vivent avec leurs propres groupes, et ont perdu un quart de leur courant en un an.',
    module: 'src/analyses/IsolatedTowns.jsx',
    load: () => import('./IsolatedTowns.jsx'),
  },
  {
    slug: 'ligne-manantali',
    title: 'Quand la ligne de Manantali tombe',
    summary: 'Une seule ligne relie les barrages du fleuve Sénégal à Bamako. Notre modèle calcule ce qui se passe quand elle s’arrête.',
    module: 'src/analyses/WesternLine.jsx',
    load: () => import('./WesternLine.jsx'),
  },
]
