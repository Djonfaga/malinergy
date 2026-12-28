import history from '@data/historique.json'
import figures from '@data/reperes.json'
import computed from '../data/calculs.json'
import { Bars } from '../charts/Bars.jsx'
import { ColumnChart } from '../charts/ColumnChart.jsx'
import { Figure } from '../charts/Figure.jsx'
import { LineChart } from '../charts/LineChart.jsx'
import { SourceLine } from '../components/text.jsx'
import { number } from '../lib/format.js'

const columnsOf = (...keys) => keys.map((key) => history.colonnes.find((column) => column.cle === key))
const figure = (key) => figures.lignes.find((row) => row.cle === key).valeur

export function PriceVsCost({ wide }) {
  const series = [
    { key: 'cout_revient_fcfa', name: 'Coût', color: 'var(--measure)' },
    { key: 'prix_moyen_fcfa', name: 'Prix', color: 'var(--context)' },
  ]
  return (
    <Figure
      wide={wide}
      title="Le prix suit une ligne droite, le coût non"
      subtitle="Prix moyen de vente et coût de revient, en FCFA par kilowattheure vendu"
      columns={columnsOf('annee', 'prix_moyen_fcfa', 'cout_revient_fcfa')}
      rows={history.lignes}
      source={<SourceLine sources={[['edm-2024', '13, 148, 149']]} table="historique" />}
    >
      <LineChart
        data={history.lignes}
        series={series}
        xLabel={(row) => String(row.annee)}
        unit="FCFA"
        endLabels
        label="De 2004 à 2024, le prix passe de 86 à 100 FCFA et le coût de 117 à 198 FCFA. L’écart se creuse à partir de 2019."
      />
    </Figure>
  )
}

export function CostItems() {
  const before = new Map(computed.charges_par_kwh['2023'].map((row) => [row.poste, row.fcfa]))
  const rows = computed.charges_par_kwh['2024'].map(({ poste, fcfa }) => ({ label: poste, poste, value: fcfa, previous: before.get(poste) }))
  return (
    <Figure
      title="Où vont les 198 francs"
      subtitle="Charges d’EDM-SA en 2024, en FCFA par kilowattheure vendu"
      columns={[{ cle: 'poste', titre: 'Poste' }, { cle: 'previous', titre: '2023', unite: 'FCFA/kWh', decimales: 1 }, { cle: 'value', titre: '2024', unite: 'FCFA/kWh', decimales: 1 }]}
      rows={rows}
      source={<SourceLine sources={[['edm-2024', '72 à 76']]} note="Charges divisées par les ventes." table="charges" />}
    >
      <Bars rows={rows} decimals={1} />
    </Figure>
  )
}

export function NetResult() {
  return (
    <Figure
      title="Des pertes presque chaque année"
      subtitle="Résultat net d’EDM-SA, en milliards de FCFA"
      columns={columnsOf('annee', 'resultat_net_mds', 'chiffre_affaires_mds')}
      rows={history.lignes}
      source={<SourceLine sources={[['edm-2024', '13, 148, 149']]} table="historique" />}
    >
      <ColumnChart
        data={history.lignes}
        series={[{ key: 'resultat_net_mds', name: 'résultat', color: 'var(--measure)' }]}
        xLabel={(row) => String(row.annee)}
        unit="milliards"
        decimals={1}
        height={260}
        label="Résultat net de 2004 à 2024. La perte la plus lourde est celle de 2023, 180 milliards ; elle est de 62 milliards en 2024."
      />
    </Figure>
  )
}

export function Debts() {
  const rows = [
    ['dettes_fournisseurs_2024', 'Fournisseurs', 'carburant, électricité achetée, matériel'],
    ['dettes_financieres_2024', 'Banques et prêteurs', 'emprunts et dettes financières'],
    ['dettes_fiscales_2024', 'Impôts et taxes', 'dus à l’État'],
  ].map(([key, label, note]) => ({ label, note, value: figure(key) }))
  return (
    <Figure
      title={`${number(rows.reduce((sum, row) => sum + row.value, 0))} milliards de dettes, au moins`}
      subtitle="Principales dettes d’EDM-SA à la fin de 2024, en milliards de FCFA"
      source={<SourceLine sources={[['edm-2024', '64 à 66']]} table="reperes" />}
    >
      <Bars rows={rows} decimals={1} />
    </Figure>
  )
}

export function BillExamples() {
  const at = (meter, kwh) => computed.factures.find((row) => row.compteur === meter && row.kwh === kwh)
  const amounts = [...new Set(computed.factures.map((row) => row.kwh))]
  const series = [{ key: 'social', name: 'Compteur 2F 5A, tarif social', color: 'var(--measure)' }, { key: 'normal', name: 'Compteur 2F 10A, tarif normal', color: 'var(--context)' }]
  const rows = amounts.map((kwh) => ({ label: `${kwh}\u00a0kWh`, kwh, social: at('2F 5A', kwh).par_kwh, normal: at('2F 10A', kwh).par_kwh, total_social: at('2F 5A', kwh).total, total_normal: at('2F 10A', kwh).total }))
  return (
    <Figure
      title="Le même courant, deux prix"
      subtitle="Prix d’un kilowattheure tout compris à Bamako, en FCFA, selon la consommation du mois"
      legend={series}
      columns={[{ cle: 'kwh', titre: 'Consommation', unite: 'kWh par mois', decimales: 0 }, { cle: 'total_social', titre: 'Facture 2F 5A', unite: 'FCFA', decimales: 0 }, { cle: 'total_normal', titre: 'Facture 2F 10A', unite: 'FCFA', decimales: 0 }]}
      rows={rows}
      source={<SourceLine sources={[['edm-simulateur']]} note="Calcul de Malinergy, au franc près celui du simulateur." table="tarifs" />}
    >
      <Bars rows={rows} series={series} />
    </Figure>
  )
}
