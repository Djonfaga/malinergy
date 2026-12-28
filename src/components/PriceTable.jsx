import tariffs from '@data/tarifs.json'
import { DataTable } from '../charts/DataTable.jsx'

const { social, normal } = tariffs.tranches

// Le tarif normal n'a que deux tranches : on les range dans celles du tarif social.
const rows = social.map(({ jusqua_kwh: end, prix }, index) => {
  const start = (social[index - 1]?.jusqua_kwh ?? 0) + 1
  return {
    usage: end ? `De ${start} à ${end} kWh` : `Au-delà de ${start - 1} kWh`,
    social: prix,
    normal: normal.find((step) => !step.jusqua_kwh || step.jusqua_kwh >= (end ?? Infinity)).prix,
  }
})

export function PriceTable() {
  return (
    <DataTable
      label="Prix du kilowattheure par tranche"
      columns={[
        { cle: 'usage', titre: 'Consommation du mois' },
        { cle: 'social', titre: 'Compteur 2F 5A', unite: 'FCFA par kWh, hors taxes', decimales: 0 },
        { cle: 'normal', titre: 'Autres compteurs', unite: 'FCFA par kWh, hors taxes', decimales: 0 },
      ]}
      rows={rows}
    />
  )
}
