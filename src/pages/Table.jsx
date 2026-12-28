import { DataTable } from '../charts/DataTable.jsx'
import { PageHeader } from '../components/text.jsx'
import { Link } from '../lib/router.jsx'
import { shortName, sourceOf, sourceUrl } from '../lib/sources.js'

// Le tableau des prix range ses tranches à part ; celui des sources affiche des liens.
function columnsOf(id, table) {
  if (table.colonnes) return table.colonnes.filter(({ cle }) => cle !== 'cle' && cle !== 'url')
  return Object.keys(table.lignes[0]).map((cle) => ({ cle, titre: NAMES[cle] ?? cle }))
}

const NAMES = {
  compteur: 'Compteur', tarif: 'Tarif', location_fcfa: 'Location du compteur, FCFA par mois hors taxes', eclairage_fcfa: 'Éclairage public à Bamako, FCFA par mois',
}

function PriceSteps({ table }) {
  const rows = Object.entries(table.tranches).flatMap(([tariff, steps]) => steps.map((step, index) => ({
    tarif: tariff,
    tranche: step.jusqua_kwh ? `de ${(steps[index - 1]?.jusqua_kwh ?? 0) + 1} à ${step.jusqua_kwh} kWh` : `au-delà de ${steps[index - 1].jusqua_kwh} kWh`,
    prix: step.prix,
    tva: step.tva ? `${table.tva_pct}\u00a0%` : 'aucune',
  })))
  return (
    <>
      <h2>Prix du kilowattheure</h2>
      <DataTable
        label="Prix du kilowattheure par tranche"
        columns={[{ cle: 'tarif', titre: 'Tarif' }, { cle: 'tranche', titre: 'Tranche du mois' }, { cle: 'prix', titre: 'Prix', unite: 'FCFA par kWh, hors taxes' }, { cle: 'tva', titre: 'TVA' }]}
        rows={rows}
      />
      <h2>Frais fixes par compteur</h2>
    </>
  )
}

function SourceList({ rows }) {
  return (
    <ul className="source-list">
      {rows.map((row) => (
        <li key={row.id}>
          <a href={row.url}>{row.titre}</a>
          <span>{row.editeur}{row.date && `, ${row.date.slice(0, 4)}`}. {row.note}</span>
        </li>
      ))}
    </ul>
  )
}

export default function Table({ id, table }) {
  return (
    <>
      <PageHeader kicker={<Link to="/donnees">Données</Link>} title={table.titre}>
        <p>{table.resume}</p>
      </PageHeader>
      <div className="wrap table-page">
        <p className="table-tools">
          <a className="button" href={`/donnees/${id}.csv`} download>Télécharger en CSV</a>
          <a className="button-quiet" href={`/donnees/${id}.json`} download>JSON</a>
          {table.source && (
            <span>
              Source : <a href={sourceUrl(table.source, table.pages)}>{sourceOf(table.source).titre}</a>, {shortName(table.source)}
              {table.pages && `, p. ${table.pages}`}
            </span>
          )}
        </p>
        {table.tranches && <PriceSteps table={table} />}
        {id === 'sources' ? <SourceList rows={table.lignes} /> : <DataTable columns={columnsOf(id, table)} rows={table.lignes} label={table.titre} sortable />}
        {table.notes?.length > 0 && (
          <>
            <h2>À savoir</h2>
            <ul className="plain-list">
              {table.notes.map((note) => <li key={note}>{note}</li>)}
            </ul>
          </>
        )}
      </div>
    </>
  )
}
