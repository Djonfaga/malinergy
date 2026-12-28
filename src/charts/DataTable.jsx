import { useMemo, useState } from 'react'
import { number } from '../lib/format.js'
import { shortName, sourceUrl } from '../lib/sources.js'

const isNumeric = (rows, key) => rows.some((row) => typeof row[key] === 'number') && rows.every((row) => row[key] === null || typeof row[key] === 'number')

function Cell({ column, row }) {
  const value = row[column.cle]
  if (value === null || value === undefined) return <span aria-label="non renseigné">–</span>
  if (column.cle.startsWith('source') && column.cle !== 'source_energie') {
    const page = row[column.cle.replace('source', 'page')]
    return <a href={sourceUrl(value, page)}>{shortName(value)}</a>
  }
  if (typeof value === 'boolean') return value ? 'oui' : 'non'
  if (typeof value !== 'number') return value
  if (column.cle === 'annee') return String(value)
  return number(value, column.decimales ?? (Number.isInteger(value) ? 0 : 2))
}

const compare = (a, b) => {
  if (a === null || a === undefined) return 1
  if (b === null || b === undefined) return -1
  return typeof a === 'number' && typeof b === 'number' ? a - b : String(a).localeCompare(String(b), 'fr')
}

// Un tableau de données. Trop large pour l'écran, il défile dans son cadre.
export function DataTable({ columns, rows, label, sortable = false }) {
  const [sort, setSort] = useState(null)
  const sorted = useMemo(() => {
    if (!sort) return rows
    return [...rows].sort((a, b) => {
      const [x, y] = [a[sort.key], b[sort.key]]
      const order = compare(x, y)
      // Les cases vides restent en bas dans les deux sens.
      return sort.descending && x !== null && y !== null ? -order : order
    })
  }, [rows, sort])

  return (
    <div className="table-frame" tabIndex={0} role="region" aria-label={`Tableau : ${label}`}>
      <table>
        <thead>
          <tr>
            {columns.map((column) => {
              const active = sort?.key === column.cle
              const title = (
                <>
                  <span className="column-name">{column.titre}</span>
                  {column.unite && <span className="unit">{column.unite}</span>}
                </>
              )
              return (
                <th
                  key={column.cle}
                  scope="col"
                  data-number={isNumeric(rows, column.cle)}
                  aria-sort={active ? (sort.descending ? 'descending' : 'ascending') : undefined}
                >
                  {sortable ? (
                    <button type="button" onClick={() => setSort({ key: column.cle, descending: active && !sort.descending })}>
                      {title}
                    </button>
                  ) : title}
                </th>
              )
            })}
          </tr>
        </thead>
        <tbody>
          {sorted.map((row, index) => (
            <tr key={columns.slice(0, 3).map((c) => row[c.cle]).join('|') + (sort ? '' : index)}>
              {columns.map((column, position) => {
                const Tag = position === 0 ? 'th' : 'td'
                return (
                  <Tag
                    key={column.cle}
                    scope={position === 0 ? 'row' : undefined}
                    data-number={isNumeric(rows, column.cle)}
                    data-long={typeof row[column.cle] === 'string' && row[column.cle].length > 40}
                  >
                    <Cell column={column} row={row} />
                  </Tag>
                )
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
