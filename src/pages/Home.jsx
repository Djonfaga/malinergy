import history from '@data/historique.json'
import figures from '@data/reperes.json'
import { analyses } from '../analyses/index.js'
import tables from '../data/tableaux.json'
import { GridMap, MAP_LEGEND } from '../charts/GridMap.jsx'
import { Legend } from '../charts/Figure.jsx'
import { Ref, Stat } from '../components/text.jsx'
import { TwentyYears } from '../figures/production.jsx'
import { number, percentChange, signed } from '../lib/format.js'
import { Link } from '../lib/router.jsx'

const [previous, current] = history.lignes.slice(-2)
const figure = (key) => figures.lignes.find((row) => row.cle === key).valeur

export default function Home() {
  return (
    <>
      <section className="hero">
        <div className="wrap hero-grid">
          <div>
            <h1 tabIndex={-1}>L’électricité du Mali, chiffre par chiffre</h1>
            <p className="lead">
              Combien le pays produit, ce qui manque, ce que ça coûte et qui paie. Chaque nombre renvoie à la page du document d’où il
              vient.
            </p>
            <p className="actions">
              <Link className="button" to="/analyses">Lire les analyses</Link>
              <Link className="button-quiet" to="/donnees">Télécharger les données</Link>
            </p>
          </div>
          <div>
            <GridMap label="Carte du Mali : les lignes à haute tension, les centrales et les villes qui vivent hors du réseau." />
            <Legend items={MAP_LEGEND} />
          </div>
        </div>
      </section>

      <section className="wrap" aria-labelledby="annee">
        <h2 id="annee" className="visually-hidden">L’année 2024 en quatre chiffres</h2>
        <dl className="stats">
          <Stat label="Produit et acheté en 2024" value={number(current.production_gwh)} unit="GWh" note={`${signed(percentChange(previous.production_gwh, current.production_gwh))} % par rapport à 2023`} />
          <Stat label="Demandé, mais non fourni" value={number(figure('non_distribuee_2024'))} unit="GWh" note={`contre ${number(figure('non_distribuee_2023'))} GWh en 2023`} />
          <Stat label="Coût d’un kilowattheure" value={number(current.cout_revient_fcfa)} unit="FCFA" note={`vendu ${number(current.prix_moyen_fcfa)} FCFA en moyenne`} />
          <Stat label="Pointe servie en 2024" value={number(current.pointe_mw)} unit="MW" note={`contre ${number(previous.pointe_mw)} MW en 2023`} />
        </dl>
        <p className="stats-source">
          Rapport annuel 2024 d’EDM-SA <Ref page="12, 13, 35 et 46" />, publié en janvier 2026. Celui de 2025 n’est pas paru.
        </p>
      </section>

      <section className="wrap section" aria-labelledby="histoire">
        <h2 id="histoire">Une année, et huit ans en arrière</h2>
        <div className="section-intro">
          <p>
            De 2004 à 2022, la production a monté chaque année. En 2024, elle est retombée sous son niveau de 2016, avec deux fois plus
            de clients à servir.
          </p>
        </div>
        <TwentyYears wide />
      </section>

      <section className="wrap section" aria-labelledby="lire">
        <h2 id="lire">À lire</h2>
        <ul className="cards">
          {analyses.map(({ slug, title, summary }) => (
            <li key={slug} className="card">
              <h3><Link to={`/analyses/${slug}`}>{title}</Link></h3>
              <p>{summary}</p>
            </li>
          ))}
        </ul>
      </section>

      <section className="wrap section" aria-labelledby="faire">
        <h2 id="faire">À vous de compter</h2>
        <ul className="cards">
          <li className="card">
            <h3><Link to="/economie#facture">Calculer une facture</Link></h3>
            <p>Votre compteur, vos kilowattheures, et la facture ligne par ligne, au franc près celle du simulateur d’EDM-SA.</p>
          </li>
          <li className="card">
            <h3><Link to="/economie#solaire">Chiffrer un kilowattheure solaire</Link></h3>
            <p>Changez le prix du chantier, le taux ou la durée, et comparez au carburant brûlé aujourd’hui.</p>
          </li>
          <li className="card">
            <h3><Link to="/donnees">Prendre les tableaux</Link></h3>
            <p>{tables.length} tableaux en CSV et en JSON, de la production depuis 2004 aux villes isolées, avec leurs sources et leurs limites.</p>
          </li>
        </ul>
      </section>
    </>
  )
}
