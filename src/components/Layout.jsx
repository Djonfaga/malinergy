import { useEffect, useId, useState } from 'react'
import { Link, useRouter } from '../lib/router.jsx'

const SECTIONS = [
  ['/analyses', 'Analyses'],
  ['/economie', 'Économie'],
  ['/ingenierie', 'Ingénierie'],
  ['/gouvernance', 'Gouvernance'],
  ['/donnees', 'Données'],
  ['/methode', 'Méthode'],
]

export const REPOSITORY = 'https://github.com/Djonfaga/malinergy'

function Logo() {
  return (
    <svg className="logo" viewBox="0 0 100 100" width="28" height="28" aria-hidden="true">
      <circle cx="50" cy="50" r="40" />
      <path d="M50 10v80M10 50h80" />
    </svg>
  )
}

function Header() {
  const { path } = useRouter()
  const [open, setOpen] = useState(false)
  const menu = useId()

  // Le menu se referme quand la page change ou avec Échap.
  const [lastPath, setLastPath] = useState(path)
  if (path !== lastPath) {
    setLastPath(path)
    setOpen(false)
  }
  useEffect(() => {
    if (!open) return undefined
    const close = (event) => event.key === 'Escape' && setOpen(false)
    window.addEventListener('keydown', close)
    return () => window.removeEventListener('keydown', close)
  }, [open])

  return (
    <header className="site-header">
      <div className="wrap site-header-row">
        <Link to="/" className="brand" aria-label="Malinergy, accueil">
          <Logo />
          <span>Malinergy</span>
        </Link>
        <button type="button" className="menu-button" aria-expanded={open} aria-controls={menu} onClick={() => setOpen(!open)}>
          {open ? 'Fermer' : 'Menu'}
        </button>
        <nav id={menu} className="site-nav" data-open={open} aria-label="Navigation principale">
          <ul>
            {SECTIONS.map(([to, label]) => (
              <li key={to}>
                <Link to={to} aria-current={path === to ? 'page' : path.startsWith(`${to}/`) ? 'true' : undefined}>
                  {label}
                </Link>
              </li>
            ))}
          </ul>
        </nav>
      </div>
    </header>
  )
}

function Footer() {
  return (
    <footer className="site-footer">
      <div className="wrap site-footer-grid">
        <div>
          <p className="site-footer-name">Malinergy</p>
          <p>
            Un projet indépendant et ouvert. Il n’est lié ni à EDM-SA, ni à l’État, ni à une entreprise. Pas de publicité, pas de
            mesure d’audience.
          </p>
        </div>
        <ul>
          <li><Link to="/donnees">Télécharger les données</Link></li>
          <li><a href="/malinergy-chiffres.pdf">Tous les chiffres en PDF</a></li>
          <li><Link to="/methode">Sources et limites</Link></li>
          <li><Link to="/methode#erreur">Signaler une erreur</Link></li>
          <li><a href={REPOSITORY}>Code et données sur GitHub</a></li>
        </ul>
        <p className="site-footer-note">
          Textes et données sous licence CC BY 4.0 : reprenez-les en citant Malinergy et la source d’origine. Carte : contributeurs
          d’OpenStreetMap (ODbL) et Natural Earth.
        </p>
      </div>
    </footer>
  )
}

export function Layout({ children }) {
  return (
    <>
      <a className="skip-link" href="#contenu">Aller au contenu</a>
      <Header />
      <main id="contenu">{children}</main>
      <Footer />
    </>
  )
}
