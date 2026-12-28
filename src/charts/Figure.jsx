import { useId } from 'react'
import { DataTable } from './DataTable.jsx'

export function Legend({ items }) {
  return (
    <ul className="legend">
      {items.map(({ name, color, pattern, shape, hollow }) => (
        <li key={name}>
          <span className="key" data-pattern={pattern} data-shape={shape} data-hollow={hollow} style={{ '--key': color }} />
          {name}
        </li>
      ))}
    </ul>
  )
}

// Un graphique complet : titre, unité, légende, dessin, source et chiffres en tableau.
export function Figure({ title, subtitle, legend, source, columns, rows, wide = false, computed = false, children }) {
  const id = useId()
  return (
    <figure className="figure" data-wide={wide} aria-labelledby={id}>
      <figcaption>
        <p className="figure-title" id={id}>{title}</p>
        {subtitle && <p className="figure-subtitle">{subtitle}</p>}
        {computed && <p className="figure-flag">Calculé par notre modèle, pas mesuré</p>}
      </figcaption>
      {legend && <Legend items={legend} />}
      {children}
      {columns && (
        <details className="figure-table">
          <summary>Voir les chiffres</summary>
          <DataTable columns={columns} rows={rows} label={title} />
        </details>
      )}
      {source}
    </figure>
  )
}
