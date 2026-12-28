import { Link } from '../lib/router.jsx'
import { shortName, sourceOf, sourceUrl } from '../lib/sources.js'
import tables from '../data/tableaux.json'

// Le titre d'une page reçoit le focus quand on y arrive par un lien interne.
export function PageHeader({ kicker, title, children }) {
  return (
    <header className="page-header wrap">
      {kicker && <p className="kicker">{kicker}</p>}
      <h1 tabIndex={-1}>{title}</h1>
      {children && <div className="lead">{children}</div>}
    </header>
  )
}

export function Section({ id, title, intro, children }) {
  return (
    <section id={id} className="section wrap" aria-labelledby={`${id}-titre`}>
      <h2 id={`${id}-titre`}>{title}</h2>
      {intro && <div className="section-intro">{intro}</div>}
      {children}
    </section>
  )
}

// « (EDM-SA, p. 18) », relié à la page du document.
export function Ref({ source = 'edm-2024', page }) {
  const pages = page && `p.\u00a0${page}`
  const label = source === 'edm-2024' && pages ? pages : [shortName(source), pages].filter(Boolean).join(', ')
  return (
    <a className="ref" href={sourceUrl(source, page)} title={`${sourceOf(source).editeur} : ${sourceOf(source).titre}`}>
      ({label})
    </a>
  )
}

export function SourceLine({ sources, table, note }) {
  const known = table && tables.find((t) => t.cle === table)
  return (
    <p className="source-line">
      Source : {sources.map(([id, page], index) => (
        <span key={id + (page ?? '')}>
          {index > 0 && ' ; '}
          <a href={sourceUrl(id, page)}>
            {shortName(id)}
            {page && `, p. ${page}`}
          </a>
        </span>
      ))}
      . {note && `${note} `}
      {known && (
        <span className="downloads">
          <Link to={`/donnees/${table}`}>Tableau complet</Link> · <a href={`/donnees/${table}.csv`} download>CSV</a>
        </span>
      )}
    </p>
  )
}

export function Callout({ title, children }) {
  return (
    <aside className="callout">
      {title && <p className="callout-title">{title}</p>}
      {children}
    </aside>
  )
}

export function Stat({ label, value, unit, note }) {
  return (
    <div className="stat">
      <dt>{label}</dt>
      <dd>
        <span className="stat-value">{value}</span>
        {unit && <span className="stat-unit">{unit}</span>}
        {note && <span className="stat-note">{note}</span>}
      </dd>
    </div>
  )
}

// Les titres d'une longue page, pour y sauter directement.
export function Contents({ items }) {
  return (
    <nav className="contents wrap" aria-label="Dans cette page">
      <ul>
        {items.map(([id, label]) => (
          <li key={id}>
            <a href={`#${id}`}>{label}</a>
          </li>
        ))}
      </ul>
    </nav>
  )
}
