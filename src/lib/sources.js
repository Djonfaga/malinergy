import sources from '@data/sources.json'

const byId = new Map(sources.lignes.map((source) => [source.id, source]))

export const allSources = sources.lignes

export function sourceOf(id) {
  const source = byId.get(id)
  if (!source) throw new Error(`source inconnue : ${id}`)
  return source
}

// Les lecteurs de PDF des navigateurs ouvrent directement la page demandée.
export function sourceUrl(id, page) {
  const { url } = sourceOf(id)
  const first = page && String(page).match(/\d+/)
  return first && url.endsWith('.pdf') ? `${url}#page=${first[0]}` : url
}

// Un nom court, à mettre entre parenthèses dans une phrase.
const SHORT = {
  'edm-2024': 'EDM-SA',
  'edm-simulateur': 'EDM-SA',
  'banque-mondiale': 'Banque mondiale',
  'fmi-2025': 'FMI',
  'loi-cree-2000': 'Journal officiel',
  'loi-amader-2003': 'Journal officiel',
  'tarifs-2002': 'Journal officiel',
  'sogem-2017': 'SOGEM',
  'nasa-power': 'NASA',
  openstreetmap: 'OpenStreetMap',
  simulation: 'modèle de Malinergy',
}

export function shortName(id) {
  return SHORT[id] ?? sourceOf(id).editeur.split(',')[0]
}
