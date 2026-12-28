import { analyses } from '../analyses/index.js'
import { PageHeader } from '../components/text.jsx'
import { Link } from '../lib/router.jsx'

export default function Analyses() {
  return (
    <>
      <PageHeader title="Analyses">
        <p>Six questions, six articles courts. Les chiffres y sont tous reliés à leur source, et les calculs refaisables.</p>
      </PageHeader>
      <ol className="wrap article-list">
        {analyses.map(({ slug, title, summary }) => (
          <li key={slug}>
            <h2><Link to={`/analyses/${slug}`}>{title}</Link></h2>
            <p>{summary}</p>
          </li>
        ))}
      </ol>
    </>
  )
}
