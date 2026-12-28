import { analyses } from './analyses/index.js'
import tables from './data/tableaux.json'

export const SITE = 'https://malinergy.vercel.app'

const tableFiles = import.meta.glob('/malinergy/data/*.json')

// Chaque page dit son adresse, son titre, sa description et comment la charger.
export const routes = [
  {
    path: '/',
    title: 'Malinergy : l’électricité du Mali, chiffre par chiffre',
    description: 'Production, coupures, prix et projets : les chiffres de l’électricité au Mali, reliés à la page du rapport officiel dont ils viennent.',
    module: 'src/pages/Home.jsx',
    load: () => import('./pages/Home.jsx'),
  },
  {
    path: '/analyses',
    title: 'Analyses',
    description: 'Six articles sur l’électricité au Mali : le carburant, les prix, la facture, le solaire, les villes isolées et la ligne de Manantali.',
    module: 'src/pages/Analyses.jsx',
    load: () => import('./pages/Analyses.jsx'),
  },
  ...analyses.map(({ slug, title, summary, module, load }) => ({
    path: `/analyses/${slug}`,
    title,
    description: summary,
    module,
    load,
    type: 'article',
  })),
  {
    path: '/economie',
    title: 'Économie de l’électricité au Mali',
    description: 'Prix de vente, coût de revient, dettes et subventions d’EDM-SA, avec un calculateur de facture et un calculateur du coût solaire.',
    module: 'src/pages/Economy.jsx',
    load: () => import('./pages/Economy.jsx'),
  },
  {
    path: '/ingenierie',
    title: 'Le réseau et les centrales du Mali',
    description: 'La carte du réseau, les centrales, la production mois par mois, la pointe du soir, les pertes et les coupures.',
    module: 'src/pages/Engineering.jsx',
    load: () => import('./pages/Engineering.jsx'),
  },
  {
    path: '/ingenierie/modele',
    title: 'Le modèle du réseau malien',
    description: 'Un modèle ouvert du réseau électrique : pannes, fréquence, place pour le solaire, mini-réseau de village. Six outils, résultats et limites.',
    module: 'src/pages/Model.jsx',
    load: () => import('./pages/Model.jsx'),
  },
  {
    path: '/gouvernance',
    title: 'Qui décide de l’électricité au Mali',
    description: 'Ministère, régulateur, EDM-SA, SOGEM, AMADER et bailleurs : qui fait quoi, les dates qui comptent et l’état des grands projets.',
    module: 'src/pages/Governance.jsx',
    load: () => import('./pages/Governance.jsx'),
  },
  {
    path: '/donnees',
    title: 'Données à télécharger',
    description: `${tables.length} tableaux sur l’électricité au Mali, en CSV et en JSON, chacun avec sa source et ses limites.`,
    module: 'src/pages/Data.jsx',
    load: () => import('./pages/Data.jsx'),
  },
  ...tables.map(({ cle, titre, resume }) => ({
    path: `/donnees/${cle}`,
    title: titre,
    description: resume,
    module: 'src/pages/Table.jsx',
    load: () => import('./pages/Table.jsx'),
    data: `malinergy/data/${cle}.json`,
    loadProps: async () => ({ id: cle, table: (await tableFiles[`/malinergy/data/${cle}.json`]()).default }),
  })),
  {
    path: '/methode',
    title: 'Méthode, sources et limites',
    description: 'D’où viennent les chiffres, ce qui est mesuré et ce qui est calculé, là où les sources se contredisent, et comment signaler une erreur.',
    module: 'src/pages/Method.jsx',
    load: () => import('./pages/Method.jsx'),
  },
]

const notFound = {
  path: '/404',
  title: 'Page introuvable',
  description: 'Cette page n’existe pas ou plus.',
  module: 'src/pages/NotFound.jsx',
  load: () => import('./pages/NotFound.jsx'),
}

export function findRoute(path) {
  const clean = path.replace(/\/+$/, '').replace(/\.html$/, '') || '/'
  return routes.find((route) => route.path === clean) ?? notFound
}

export async function loadRoute(route) {
  const [page, props] = await Promise.all([route.load(), route.loadProps?.()])
  return { path: route.path, Page: page.default, props, head: headOf(route) }
}

function headOf(route) {
  return {
    title: route.path === '/' ? route.title : `${route.title} | Malinergy`,
    heading: route.title,
    description: route.description,
    canonical: SITE + (route.path === '/' ? '/' : route.path),
    type: route.type ?? 'website',
  }
}
