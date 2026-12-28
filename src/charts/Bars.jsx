import { number } from '../lib/format.js'

// Des barres couchées, chacune avec son chiffre. Une ou deux séries par ligne.
export function Bars({ rows, series = [{ key: 'value', name: '', color: 'var(--measure)' }], unit, decimals = 0, max }) {
  const top = max ?? Math.max(...rows.flatMap((row) => series.map((s) => row[s.key] ?? 0)))
  return (
    <ul className="bars">
      {rows.map((row) => (
        <li key={row.label}>
          <span className="bars-label">
            {row.label}
            {row.note && <small>{row.note}</small>}
          </span>
          <span className="bars-values">
            {series.map((s) => (
              <span className="bar" key={s.key}>
                <span
                  className="bar-fill"
                  data-empty={!row[s.key]}
                  style={{ width: `${(100 * (row[s.key] ?? 0)) / top}%`, background: row.colors?.[s.key] ?? row.color ?? s.color }}
                />
                <span className="bar-number">
                  {s.name && <span className="visually-hidden">{s.name} : </span>}
                  {number(row[s.key], decimals)}
                  {unit && <span className="bar-unit">{`\u00a0${unit}`}</span>}
                </span>
              </span>
            ))}
          </span>
        </li>
      ))}
    </ul>
  )
}
