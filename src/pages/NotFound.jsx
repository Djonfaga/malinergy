import { PageHeader } from '../components/text.jsx'
import { Link } from '../lib/router.jsx'

export default function NotFound() {
  return (
    <PageHeader title="Cette page n’existe pas">
      <p>
        Elle a peut-être changé d’adresse avec la nouvelle version du site. Repartez de <Link to="/">l’accueil</Link>, des{' '}
        <Link to="/analyses">analyses</Link> ou des <Link to="/donnees">données</Link>.
      </p>
    </PageHeader>
  )
}
