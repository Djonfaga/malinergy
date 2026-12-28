import { useMemo, useState } from 'react'
import border from '@data/carte.json'
import isolated from '@data/villes_isolees.json'
import grid from '../data/reseau.json'
import { number } from '../lib/format.js'
import { useWidth } from './useWidth.js'

// Trois cadrages, en degrés : ouest, sud, est, nord.
const VIEWS = {
  country: { name: 'Tout le pays', box: [-12.7, 9.9, 4.6, 25.3] },
  grid: { name: 'Le réseau', box: [-12.5, 10.1, -4.4, 15.6] },
  bamako: { name: 'Bamako', box: [-8.19, 12.4, -7.72, 12.78] },
}
const COS = Math.cos((15 * Math.PI) / 180)

// Place du nom autour du point : décalage en pixels et alignement. Les autres points se lisent à l'infobulle.
const LABELS = {
  country: {
    Bamako: [9, 13, 'start'], 'Kayes Médine': [-2, -9, 'middle', 'Kayes'], Manantali: [2, 15, 'middle'], 'Ségou|225': [4, -9, 'middle', 'Ségou'],
    'Sikasso|225': [9, 5, 'start', 'Sikasso'], 'Mopti-Sévaré': [13, 4, 'start', 'Mopti'], Tombouctou: [0, -14, 'middle'], Gao: [13, 4, 'start'], Kidal: [10, 4, 'start'],
  },
  grid: {
    Bamako: [-10, 16, 'end'], 'Kayes Médine': [10, -3, 'start', 'Kayes'], Manantali: [0, 18, 'middle'], Kita: [0, -11, 'middle'], Gouina: [-9, 14, 'end'], Félou: [-9, 13, 'end'],
    'Ségou|225': [6, -9, 'start', 'Ségou'], 'Koutiala|225': [10, 4, 'start', 'Koutiala'], 'Sikasso|225': [-9, 17, 'end', 'Sikasso'], 'Bougouni|225': [9, -6, 'start', 'Bougouni'],
    'Sélingué|150': [-10, 4, 'end', 'Sélingué'], Niono: [10, 4, 'start'], Fana: [0, 17, 'middle'], Koulikoro: [8, -6, 'start'], Sanankoroba: [9, 11, 'start'], 'Mopti-Sévaré': [-14, 4, 'end', 'Mopti'],
    'Yanfolila|63': [0, 16, 'middle', 'Yanfolila'],
  },
  bamako: {
    'Bamako Kodialani': [0, 18, 'middle', 'Kodialani'], 'Bamako Kalaban Coro': [0, 18, 'middle', 'Kalaban Coro'], 'Bamako Sirakoro': [10, 4, 'start', 'Sirakoro'],
    'Bamako Lafia': [-10, 4, 'end', 'Lafia'], 'Bamako Balingué': [2, -11, 'middle', 'Balingué'], 'Bamako DCO': [10, -4, 'start', 'DCO'],
    'Bamako Darsalam': [-9, -8, 'end', 'Darsalam'], Kati: [10, 4, 'start'], 'Bamako Sotuba': [10, 4, 'start', 'Sotuba'], 'Bamako Balkou': [10, -5, 'start', 'Balkou'],
    'Bamako Badalabougou': [10, 9, 'start', 'Badalabougou'], Sanankoroba: [10, 4, 'start'],
  },
}

// Sur un téléphone, ces noms se toucheraient.
const WIDE_ONLY = new Set(['Fana', 'Gouina', 'Félou', 'Yanfolila', 'Koulikoro', 'Badalabougou', 'Koutiala'])

const SHAPES = { hydraulique: 'circle', thermique: 'square', solaire: 'diamond', batterie: 'circle' }
const COLORS = { hydraulique: 'var(--hydro)', thermique: 'var(--thermal)', solaire: 'var(--solar)', batterie: 'var(--ink-600)' }
const isBamako = (station) => station.zone === 'Bamako'
const mean = (rows, key) => rows.reduce((sum, row) => sum + row[key], 0) / rows.length

function Marker({ x, y, size, source, planned }) {
  const shape = SHAPES[source]
  const color = COLORS[source] ?? 'var(--ink-950)'
  const paint = planned ? { fill: 'var(--surface)', stroke: color, strokeWidth: 2 } : { fill: color, stroke: 'var(--surface)', strokeWidth: 1.5 }
  if (shape === 'square') return <rect x={x - size} y={y - size} width={2 * size} height={2 * size} rx="1.5" {...paint} />
  if (shape === 'diamond') return <rect x={x - size} y={y - size} width={2 * size} height={2 * size} rx="1.5" transform={`rotate(45 ${x} ${y})`} {...paint} />
  return <circle cx={x} cy={y} r={size + 0.5} {...paint} />
}

// Réunit les postes de Bamako en un point, sauf sur le plan de Bamako.
function useNetwork(view) {
  return useMemo(() => {
    const split = view === 'bamako'
    const bamako = grid.postes.filter(isBamako)
    const cluster = { id: 'BAMAKO', nom: 'Bamako', latitude: mean(bamako, 'latitude'), longitude: mean(bamako, 'longitude'), members: bamako, en_service: true }
    const stations = split ? grid.postes : [...grid.postes.filter((s) => !isBamako(s)), cluster]
    const home = new Map(grid.postes.map((s) => [s.id, !split && isBamako(s) ? cluster : s]))
    const plants = new Map()
    for (const plant of grid.centrales) {
      const { id } = home.get(plant.poste)
      plants.set(id, [...(plants.get(id) ?? []), plant])
    }
    const lines = grid.lignes.map((line) => ({ ...line, a: home.get(line.de), b: home.get(line.vers) })).filter((line) => line.a !== line.b)
    // La plus grande centrale en service donne son symbole au poste.
    const main = (id) => [...(plants.get(id) ?? [])].sort((p, q) => q.en_service - p.en_service || q.puissance_mw - p.puissance_mw)[0]
    return { stations: stations.map((s) => ({ ...s, plants: plants.get(s.id) ?? [], main: main(s.id) })), lines }
  }, [view])
}

function StationTip({ station }) {
  return (
    <>
      <p className="tooltip-title">{station.nom.replace('Bamako ', '')}</p>
      <p>{station.members ? `${station.members.length} postes autour de la ville` : `Poste ${station.tensions_kv.join(' / ')} kV${station.en_service ? '' : ', en projet'}`}</p>
      {station.plants.length > 0 && (
        <ul>
          {station.plants.filter((p) => !station.members || p.en_service).map((plant) => (
            <li key={plant.id}>
              <span className="key" data-shape={SHAPES[plant.source_energie]} style={{ '--key': COLORS[plant.source_energie] }} />
              <strong>{number(plant.puissance_mw)} MW</strong> <span>{plant.nom}{plant.en_service ? '' : ' (pas en service)'}</span>
            </li>
          ))}
        </ul>
      )}
    </>
  )
}

function TownTip({ town }) {
  return (
    <>
      <p className="tooltip-title">{town.ville}</p>
      <ul>
        <li><strong>{number(town.production_2024_mwh / 1000, 1)} GWh</strong> <span>en 2024, {number(town.production_2023_mwh / 1000, 1)} en 2023</span></li>
        <li><strong>{number(town.clients)}</strong> <span>clients, {town.alimentation}</span></li>
      </ul>
    </>
  )
}

export function GridMap({ views = ['country'], label }) {
  const [view, setView] = useState(views[0])
  const [ref, width] = useWidth()
  const [active, setActive] = useState(null)
  const { stations, lines } = useNetwork(view)

  const [west, south, east, north] = VIEWS[view].box
  const scale = width / ((east - west) * COS)
  const height = Math.round((north - south) * scale)
  const place = (lon, lat) => [(lon - west) * COS * scale, (north - lat) * scale]
  const shape = (points) => points.map(([lon, lat], i) => `${i ? 'L' : 'M'}${place(lon, lat).map((v) => v.toFixed(1)).join(',')}`).join('')
  const small = width < 480

  const towns = view === 'bamako' ? [] : isolated.lignes
  const inside = ([x, y]) => x > -4 && y > -4 && x < width + 4 && y < height + 4
  const markers = [
    ...towns.map((town) => ({ key: town.ville, town, at: place(town.longitude, town.latitude), size: Math.max(2.2, Math.sqrt(town.production_2024_mwh) * (small ? 0.055 : 0.075)) })),
    ...stations.map((station) => ({ key: station.id, station, at: place(station.longitude, station.latitude), size: station.main ? (small ? 4.5 : 5.5) : 3 })),
  ].filter((marker) => inside(marker.at))
  const reading = [...markers].sort((a, b) => a.at[0] - b.at[0])

  function nearest(event) {
    const box = ref.current.getBoundingClientRect()
    const [px, py] = [event.clientX - box.left, event.clientY - box.top]
    const distance = ({ at, size }) => Math.hypot(at[0] - px, at[1] - py) - size
    const best = markers.reduce((a, b) => (distance(b) < distance(a) ? b : a))
    setActive(distance(best) < 16 ? best.key : null)
  }

  function onKeyDown(event) {
    if (event.key === 'Escape') setActive(null)
    const move = { ArrowRight: 1, ArrowLeft: -1 }[event.key]
    if (!move) return
    event.preventDefault()
    const from = reading.findIndex((marker) => marker.key === active)
    const next = from === -1 ? (move > 0 ? 0 : reading.length - 1) : (from + move + reading.length) % reading.length
    setActive(reading[next].key)
  }

  const current = markers.find((marker) => marker.key === active)
  const labels = LABELS[view]

  return (
    <div className="map">
      {views.length > 1 && (
        <div className="segmented" role="group" aria-label="Cadrage de la carte">
          {views.map((key) => (
            <button type="button" key={key} aria-pressed={view === key} onClick={() => { setView(key); setActive(null) }}>
              {VIEWS[key].name}
            </button>
          ))}
        </div>
      )}
      <div
        ref={ref}
        className="plot map-plot"
        style={{ aspectRatio: `${((east - west) * COS).toFixed(3)} / ${(north - south).toFixed(3)}` }}
        tabIndex={0}
        role="group"
        aria-label={`${label} Les flèches gauche et droite passent d’un lieu à l’autre.`}
        onPointerMove={nearest}
        onPointerDown={nearest}
        onPointerLeave={(event) => event.pointerType === 'mouse' && setActive(null)}
        onKeyDown={onKeyDown}
        onBlur={() => setActive(null)}
      >
        <svg viewBox={`0 0 ${width} ${height}`} aria-hidden="true" focusable="false">
          <path className="map-land" d={`${shape(border.contour)}Z`} />
          {border.fleuves.map((river, index) => <path key={index} className="map-river" d={shape(river.points)} />)}
          {lines.map((line) => (
            <path
              key={line.id}
              className="map-line"
              data-voltage={line.tension_kv >= 225 ? 'high' : line.tension_kv >= 150 ? 'medium' : 'low'}
              data-planned={!line.en_service}
              d={shape([[line.a.longitude, line.a.latitude], [line.b.longitude, line.b.latitude]])}
            />
          ))}
          {markers.map(({ key, town, station, at: [x, y], size }) => town
            ? <circle key={key} className="map-town" cx={x} cy={y} r={size} />
            : station.main
              ? <Marker key={key} x={x} y={y} size={size} source={station.main.source_energie} planned={!station.main.en_service} />
              : <circle key={key} className="map-station" cx={x} cy={y} r={size} />)}
          {current && <circle className="map-active" cx={current.at[0]} cy={current.at[1]} r={current.size + 5} />}
          {markers.map(({ key, town, station, at: [x, y] }) => {
            const name = town?.ville ?? station.nom
            const spec = labels[name] ?? labels[`${name}|${station?.tensions_kv?.[0]}`]
            if (!spec || (small && WIDE_ONLY.has(spec[3] ?? name))) return null
            const [dx, dy, anchor, short] = spec
            return <text key={key} className="map-label" x={x + dx} y={y + dy} textAnchor={anchor}>{short ?? name}</text>
          })}
        </svg>
        <div aria-live="polite">
          {current && (
            <div className="tooltip" data-side={current.at[0] > width / 2 ? 'left' : 'right'} style={{ left: `${(100 * current.at[0]) / width}%`, top: `${(100 * current.at[1]) / height}%` }}>
              {current.town ? <TownTip town={current.town} /> : <StationTip station={current.station} />}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export const MAP_LEGEND = [
  { name: 'Barrage', color: 'var(--hydro)', shape: 'circle' },
  { name: 'Centrale thermique', color: 'var(--thermal)', shape: 'square' },
  { name: 'Centrale solaire', color: 'var(--solar)', shape: 'diamond' },
  { name: 'Centrale en projet ou en chantier', color: 'var(--solar)', shape: 'diamond', hollow: true },
  { name: 'Ville hors réseau, selon sa production', color: 'var(--town)', shape: 'circle' },
  { name: 'Ligne en service', color: 'var(--indigo-950)', shape: 'line' },
  { name: 'Ligne en projet ou en chantier', color: 'var(--indigo-950)', shape: 'dashed' },
]
