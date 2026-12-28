import tables from '../data/tableaux.json'
import { PageHeader } from '../components/text.jsx'
import { Link } from '../lib/router.jsx'

const themes = [...new Set(tables.map((table) => table.theme))]

export default function Data() {
  return (
    <>
      <PageHeader title="Données">
        <p>
          {tables.length} tableaux à lire ici ou à télécharger. Les CSV s’ouvrent d’un double-clic dans un tableur en français ; les JSON
          gardent les notes et les sources. <a href="/malinergy-chiffres.pdf">Tout est aussi dans un PDF</a>.
        </p>
      </PageHeader>
      {themes.map((theme) => (
        <section className="wrap section" key={theme} aria-label={theme}>
          <h2>{theme}</h2>
          <ul className="dataset-list">
            {tables.filter((table) => table.theme === theme).map(({ cle, titre, resume, lignes }) => (
              <li key={cle}>
                <div>
                  <h3><Link to={`/donnees/${cle}`}>{titre}</Link></h3>
                  <p>{resume}</p>
                </div>
                <p className="dataset-meta">
                  <span>{lignes} lignes</span>
                  <a href={`/donnees/${cle}.csv`} download aria-label={`${titre}, en CSV`}>CSV</a>
                  <a href={`/donnees/${cle}.json`} download aria-label={`${titre}, en JSON`}>JSON</a>
                </p>
              </li>
            ))}
          </ul>
        </section>
      ))}
      <section className="wrap section" aria-label="Licence">
        <h2>Réutiliser</h2>
        <p className="section-intro">
          Les tableaux sont sous licence CC BY 4.0 : citez Malinergy et la source indiquée. Les positions des villes viennent
          d’OpenStreetMap et gardent sa licence, l’ODbL.
        </p>
      </section>
    </>
  )
}
