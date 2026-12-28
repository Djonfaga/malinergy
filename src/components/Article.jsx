import { analyses } from '../analyses/index.js'
import { Link } from '../lib/router.jsx'
import { sourceOf, sourceUrl } from '../lib/sources.js'
import { PageHeader } from './text.jsx'

// Un article : titre, chapeau, corps, sources, puis l'article suivant.
export function Article({ slug, date = '28 décembre 2026', sources, children }) {
  const index = analyses.findIndex((article) => article.slug === slug)
  const { title, summary } = analyses[index]
  const next = analyses[(index + 1) % analyses.length]
  return (
    <article>
      <PageHeader kicker={<Link to="/analyses">Analyses</Link>} title={title}>
        <p>{summary}</p>
      </PageHeader>
      <div className="wrap prose">
        <p className="dateline">Mis à jour le {date}</p>
        {children}
        <h2>Sources</h2>
        <ul className="source-list">
          {sources.map(([id, pages]) => (
            <li key={id}>
              <a href={sourceUrl(id, pages)}>{sourceOf(id).titre}</a>
              <span>{sourceOf(id).editeur}{pages && `, p. ${pages}`}</span>
            </li>
          ))}
        </ul>
        <p className="next-article">
          À lire ensuite : <Link to={`/analyses/${next.slug}`}>{next.title}</Link>
        </p>
      </div>
    </article>
  )
}
