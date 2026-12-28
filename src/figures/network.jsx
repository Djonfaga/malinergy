import access from '@data/acces.json'
import isolated from '@data/villes_isolees.json'
import computed from '../data/calculs.json'
import model from '../data/modele.json'
import { Bars } from '../charts/Bars.jsx'
import { ColumnChart } from '../charts/ColumnChart.jsx'
import { Figure } from '../charts/Figure.jsx'
import { LineChart } from '../charts/LineChart.jsx'
import { SourceLine } from '../components/text.jsx'
import { number } from '../lib/format.js'
import { monthLabel, SOURCES } from './production.jsx'

const MODEL = [['simulation']]
const asLines = (series) => series.map((s) => ({ ...s, shape: 'line' }))

export function Outages() {
  const series = [
    { key: 'sur_defaut', name: 'Pannes', color: 'var(--context)' },
    { key: 'programmees', name: 'Coupures programmées', color: 'var(--measure)' },
  ]
  return (
    <Figure
      title="Deux fois plus de coupures programmées qu’en 2023"
      subtitle="Interruptions sur les lignes, tous réseaux, nombre par an"
      legend={series}
      columns={[{ cle: 'annee', titre: 'Année' }, { cle: 'sur_defaut', titre: 'Pannes', decimales: 0 }, { cle: 'programmees', titre: 'Programmées', decimales: 0 }, { cle: 'duree_heures', titre: 'Durée cumulée', unite: 'h', decimales: 0 }]}
      rows={computed.coupures}
      source={<SourceLine sources={[['edm-2024', '109 à 114']]} note="Une interruption compte une fois par ligne." table="interruptions" />}
    >
      <ColumnChart
        data={computed.coupures}
        series={series}
        xLabel={(row) => String(row.annee)}
        unit="coupures"
        total="en tout"
        height={260}
        label="Interruptions de 2020 à 2024 : de 8 230 à 14 123 par an."
      />
    </Figure>
  )
}

export function ServedAndMissing() {
  const missing = { key: 'non_servi_gwh', name: 'Demandé, non fourni', pattern: true }
  const series = [...SOURCES, missing]
  return (
    <Figure
      computed
      title="Ce qui est arrivé, ce qui a manqué"
      subtitle="Réseau interconnecté, 2024, en GWh au départ des centrales"
      legend={series}
      columns={[{ cle: 'mois', titre: 'Mois' }, ...SOURCES.map((s) => ({ cle: s.key, titre: s.name, unite: 'GWh', decimales: 1 })), { cle: 'non_servi_gwh', titre: 'Non fourni', unite: 'GWh', decimales: 1 }]}
      rows={model.mois_servis}
      source={<SourceLine sources={[['simulation'], ['edm-2024', '46, 94']]} note="EDM-SA publie le manque de l’année, le modèle le répartit par mois." />}
    >
      <ColumnChart
        data={model.mois_servis}
        series={series}
        xLabel={monthLabel}
        xTitle={(row) => `${row.mois} 2024`}
        unit="GWh"
        decimals={1}
        height={300}
        label="Énergie servie et énergie manquante, mois par mois. Le manque dépasse chaque mois 130 GWh."
      />
    </Figure>
  )
}

export function IsolatedOutput({ limit = 14 }) {
  const rows = isolated.lignes.slice(0, limit).map((row) => ({ label: row.ville, note: row.alimentation, before: row.production_2023_mwh / 1000, after: row.production_2024_mwh / 1000 }))
  const series = [{ key: 'before', name: '2023', color: 'var(--previous)' }, { key: 'after', name: '2024', color: 'var(--town)' }]
  return (
    <Figure
      title="Mopti a perdu presque la moitié de son courant"
      subtitle={`Production des ${limit} plus grandes villes isolées, en GWh`}
      legend={series}
      source={<SourceLine sources={[['edm-2024', isolated.pages]]} table="villes_isolees" />}
    >
      <Bars rows={rows} series={series} decimals={1} />
    </Figure>
  )
}

export function Access() {
  const series = [
    { key: 'villes_pct', name: 'Villes', color: 'var(--context)' },
    { key: 'ensemble_pct', name: 'Ensemble', color: 'var(--measure)' },
    { key: 'campagnes_pct', name: 'Campagnes', color: 'var(--context)' },
  ]
  return (
    <Figure
      title="La moitié du pays est raccordée"
      subtitle="Part de la population qui a l’électricité chez elle, en %"
      columns={access.colonnes}
      rows={access.lignes}
      source={<SourceLine sources={[['banque-mondiale']]} note="Enquêtes et modèle ; une baisse d’un an sur l’autre peut venir d’un changement d’enquête." table="acces" />}
    >
      <LineChart data={access.lignes} series={series} xLabel={(row) => String(row.annee)} unit="%" decimals={1} domain={[0, 100]} height={280} endLabels label="Accès à l’électricité de 2004 à 2024 : 16 à 50 % de la population." />
    </Figure>
  )
}

const TRACES = {
  moteur: { name: 'Un moteur de 12,5 MW s’arrête, soir d’avril', color: 'var(--ink-950)' },
  ligne: { name: 'La ligne de l’ouest tombe, soir d’avril', color: 'var(--hydro)' },
  ligne_solaire: { name: 'Elle tombe à midi, avec 250 MW de solaire', color: 'var(--solar)' },
  ligne_solaire_reserve: { name: 'Le même midi, le solaire garde 10 % en réserve', color: 'var(--measure)' },
}
const { temps_s: seconds, ...curves } = model.courbes
const traceRows = seconds.map((time, index) => ({ time, ...Object.fromEntries(Object.entries(curves).map(([key, values]) => [key, values[index]])) }))

export function Frequency({ traces, title }) {
  const series = traces.map((key) => ({ key, ...TRACES[key] }))
  return (
    <Figure
      computed
      title={title}
      subtitle="Fréquence du réseau, en hertz, avant et après la panne de la cinquième seconde"
      legend={asLines(series)}
      columns={[{ cle: 'cas', titre: 'Panne' }, { cle: 'perdu_mw', titre: 'Perdu', unite: 'MW', decimales: 0 }, { cle: 'chute_hz_s', titre: 'Chute', unite: 'Hz par seconde', decimales: 2 }, { cle: 'minimum_hz', titre: 'Plus bas', unite: 'Hz', decimales: 2 }, { cle: 'coupe_mw', titre: 'Clients coupés', unite: 'MW', decimales: 0 }]}
      rows={model.frequence}
      source={<SourceLine sources={MODEL} />}
    >
      <LineChart
        data={traceRows}
        series={series}
        xLabel={(row) => `${number(row.time)} s`}
        xTitle={(row) => `${number(row.time, 1)} s`}
        unit="Hz"
        decimals={2}
        domain={[47.5, 50.5]}
        every={(width) => (width < 420 ? 100 : 50)}
        reference={{ value: 49, name: 'premières coupures' }}
        height={320}
        label="Courbes de fréquence après une panne."
      />
    </Figure>
  )
}

export function Hosting() {
  const wanted = ['Bamako Kodialani 225', 'Ségou 150', 'Sikasso 225', 'Kita 33', 'Bamako Sirakoro 30', 'Kayes 30', 'Ségou 30', 'Sikasso 33', 'Bougouni 33', 'Niono 63']
  const rows = wanted.map((start) => model.accueil.find((row) => row.poste.startsWith(start))).map((row) => ({ label: row.poste.replace('Bamako ', ''), note: `limite : ${row.limite}`, value: row.mw }))
  return (
    <Figure
      computed
      title="La place dépend de la tension, pas de la ville"
      subtitle="Solaire que chaque poste peut accueillir seul, en MW"
      columns={[{ cle: 'poste', titre: 'Poste' }, { cle: 'mw', titre: 'Place', unite: 'MW', decimales: 0 }, { cle: 'limite', titre: 'Ce qui bloque' }]}
      rows={model.accueil}
      source={<SourceLine sources={MODEL} note="Puissances des transformateurs en partie estimées." />}
    >
      <Bars rows={rows} series={[{ key: 'value', name: '', color: 'var(--solar)' }]} />
    </Figure>
  )
}

export function Village() {
  const rows = model.village.map((row) => ({ label: row.installation, note: `${row.panneaux_kwc}\u00a0kWc, ${row.batterie_kwh}\u00a0kWh de batteries, groupe de ${row.groupe_kw}\u00a0kW`, value: row.litres_par_kwh }))
  return (
    <Figure
      computed
      title="Sans batterie, le solaire économise peu de gasoil"
      subtitle="Mini-réseau d’un village de 520 MWh par an, en litres de gasoil par kilowattheure servi"
      columns={[{ cle: 'installation', titre: 'Installation' }, { cle: 'litres_par_an', titre: 'Gasoil', unite: 'litres par an', decimales: 0 }, { cle: 'solaire_perdu_pct', titre: 'Solaire perdu', unite: '%', decimales: 0 }]}
      rows={model.village}
      source={<SourceLine sources={[['simulation'], ['nasa-power']]} note="Village imaginaire, ensoleillement réel de 2024." />}
    >
      <Bars rows={rows} decimals={2} series={[{ key: 'value', name: '', color: 'var(--thermal)' }]} />
    </Figure>
  )
}

export function KitaMonths() {
  const series = [
    { key: 'mesure_gwh', name: 'Mesuré par EDM-SA', color: 'var(--solar)' },
    { key: 'calcule_gwh', name: 'Calculé par le modèle', color: 'var(--ink-950)' },
  ]
  return (
    <Figure
      title="Le modèle face à la mesure : la centrale de Kita"
      subtitle="Production de chaque mois de 2024, en GWh"
      legend={asLines(series)}
      columns={[{ cle: 'mois', titre: 'Mois' }, { cle: 'mesure_gwh', titre: 'Mesuré', unite: 'GWh', decimales: 2 }, { cle: 'calcule_gwh', titre: 'Calculé', unite: 'GWh', decimales: 2 }]}
      rows={model.kita}
      source={<SourceLine sources={[['edm-2024', '94'], ['nasa-power'], ['simulation']]} />}
    >
      <LineChart data={model.kita} series={series} xLabel={monthLabel} xTitle={(row) => `${row.mois} 2024`} unit="GWh" decimals={2} height={240} label="Production mensuelle de Kita, mesurée et calculée." />
    </Figure>
  )
}
