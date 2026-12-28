import balance from '@data/bilan_energie.json'
import plants from '@data/centrales.json'
import history from '@data/historique.json'
import months from '@data/production_mensuelle.json'
import computed from '../data/calculs.json'
import { Bars } from '../charts/Bars.jsx'
import { ColumnChart } from '../charts/ColumnChart.jsx'
import { Figure } from '../charts/Figure.jsx'
import { SourceLine } from '../components/text.jsx'

const HYDRO = { key: 'hydraulique_gwh', name: 'Barrages', color: 'var(--hydro)' }
const THERMAL = { key: 'thermique_gwh', name: 'Thermique', color: 'var(--thermal)' }
const IMPORTS = { key: 'importations_gwh', name: 'Côte d’Ivoire', color: 'var(--imports)' }
const SOLAR = { key: 'solaire_gwh', name: 'Solaire', color: 'var(--solar)' }
export const SOURCES = [HYDRO, THERMAL, IMPORTS, SOLAR]

const shortMonth = { janvier: 'janv.', février: 'févr.', juillet: 'juil.', septembre: 'sept.', octobre: 'oct.', novembre: 'nov.', décembre: 'déc.', avril: 'avr.' }
export const monthLabel = (row) => shortMonth[row.mois.toLowerCase()] ?? row.mois.toLowerCase()

const columnsOf = (table, ...keys) => keys.map((key) => table.colonnes.find((column) => column.cle === key))

export function TwentyYears({ wide }) {
  const series = [HYDRO, { key: 'autres_gwh', name: 'Thermique, importations et solaire', color: 'var(--thermal)' }]
  return (
    <Figure
      wide={wide}
      title="Vingt ans de production, puis la chute"
      subtitle="Électricité produite et achetée par EDM-SA, en GWh par an"
      legend={series}
      columns={columnsOf(history, 'annee', 'hydraulique_gwh', 'autres_gwh', 'production_gwh')}
      rows={history.lignes}
      source={<SourceLine sources={[['edm-2024', '12, 148, 149']]} table="historique" />}
    >
      <ColumnChart
        data={history.lignes}
        series={series}
        xLabel={(row) => String(row.annee)}
        unit="GWh"
        total="en tout"
        label="Production annuelle de 2004 à 2024 : elle monte de 631 à 2 887 GWh en 2022, puis tombe à 1 843 GWh en 2024."
      />
    </Figure>
  )
}

export function FiveYears() {
  const rows = history.lignes.filter((row) => row.annee >= 2020)
  return (
    <Figure
      title="Le thermique s’effondre, les barrages tiennent"
      subtitle="Production et achats par source, en GWh par an"
      legend={SOURCES}
      columns={columnsOf(history, 'annee', ...SOURCES.map((s) => s.key), 'production_gwh')}
      rows={rows}
      source={<SourceLine sources={[['edm-2024', '12']]} table="historique" />}
    >
      <ColumnChart
        data={rows}
        series={SOURCES}
        xLabel={(row) => String(row.annee)}
        unit="GWh"
        total="en tout"
        height={280}
        label="Production par source de 2020 à 2024. Le thermique passe de 1 534 GWh en 2023 à 679 GWh en 2024."
      />
    </Figure>
  )
}

export function MonthByMonth() {
  return (
    <Figure
      title="L’année 2024, mois par mois"
      subtitle="Production et achats, tout le pays, en GWh"
      legend={SOURCES}
      columns={columnsOf(months, 'mois', ...SOURCES.map((s) => s.key), 'total_gwh')}
      rows={months.lignes}
      source={<SourceLine sources={[['edm-2024', months.pages]]} table="production_mensuelle" />}
    >
      <ColumnChart
        data={months.lignes}
        series={SOURCES}
        xLabel={monthLabel}
        xTitle={(row) => `${row.mois.toLowerCase()} 2024`}
        unit="GWh"
        decimals={1}
        total="en tout"
        height={280}
        label="Production de chaque mois de 2024, par source."
      />
    </Figure>
  )
}

const COLORS = { hydraulique: 'var(--hydro)', thermique: 'var(--thermal)', importations: 'var(--imports)', solaire: 'var(--solar)' }

const powerOf = (row) => `${String(row.puissance_mw).replace('.', ',')}\u00a0${row.source_energie === 'solaire' ? 'MWc' : 'MW'}`

export function PlantOutput() {
  const rows = plants.lignes
    .filter((row) => row.production_2023_gwh > 0)
    .sort((a, b) => b.production_2023_gwh - a.production_2023_gwh)
    .map((row) => ({ label: row.centrale, note: `${row.source_energie}, ${row.puissance_mw ? powerOf(row) : 'arrêtée avant la fin de 2024'}`, before: row.production_2023_gwh, after: row.production_2024_gwh, colors: { after: COLORS[row.source_energie] } }))
  const series = [{ key: 'before', name: '2023', color: 'var(--previous)' }, { key: 'after', name: '2024' }]
  return (
    <Figure
      title="Ce que chaque centrale a produit"
      subtitle="Réseau interconnecté, en GWh"
      legend={[{ name: 'En 2023', color: 'var(--previous)' }, ...SOURCES.map(({ name, color }) => ({ name: `${name}, 2024`, color }))]}
      source={<SourceLine sources={[['edm-2024', '92']]} table="centrales" />}
    >
      <Bars rows={rows} series={series} />
    </Figure>
  )
}

export function EveningPeak() {
  const rows = plants.lignes
    .filter((row) => row.pointe_2024_mw > 0)
    .sort((a, b) => b.pointe_2024_mw - a.pointe_2024_mw)
    .map((row) => ({ label: row.centrale, value: row.pointe_2024_mw, color: COLORS[row.source_energie] }))
  return (
    <Figure
      title="Qui a porté le soir le plus chargé"
      subtitle="Puissance fournie le 3 février 2024 à 22 h, en MW. Total : 385,67 MW"
      legend={SOURCES.slice(0, 3)}
      source={<SourceLine sources={[['edm-2024', '35']]} table="centrales" />}
    >
      <Bars rows={rows} decimals={1} />
    </Figure>
  )
}

export function LossSteps() {
  const steps = balance.lignes.map((row) => ({ label: row.etape, value: row.reseau_gwh }))
  return (
    <Figure
      title="De la centrale à la facture"
      subtitle="Réseau interconnecté, 2024, en GWh"
      columns={[{ cle: 'etape', titre: 'Où l’énergie disparaît' }, { cle: 'gwh', titre: 'Perdu', unite: 'GWh', decimales: 0 }, { cle: 'pct', titre: 'Part', unite: '% de la production', decimales: 1 }]}
      rows={computed.pertes_par_etape}
      source={<SourceLine sources={[['edm-2024', '86, 87']]} table="bilan_energie" />}
    >
      <Bars rows={steps} />
    </Figure>
  )
}
