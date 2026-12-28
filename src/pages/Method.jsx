import conflicts from '@data/contradictions.json'
import computed from '../data/calculs.json'
import { DataTable } from '../charts/DataTable.jsx'
import { REPOSITORY } from '../components/Layout.jsx'
import { Contents, PageHeader, Section } from '../components/text.jsx'
import { Link } from '../lib/router.jsx'
import { allSources } from '../lib/sources.js'

const KINDS = [
  ['officiel', 'Documents officiels'],
  ['institution', 'Institutions internationales'],
  ['mesure', 'Mesures et cartes'],
  ['recherche', 'Recherche'],
  ['presse', 'Presse'],
  ['encyclopédie', 'Encyclopédie'],
  ['calcul', 'Nos calculs'],
]

const WORDS = [
  ['Kilowattheure (kWh)', 'L’énergie d’un appareil de 1 000 watts pendant une heure. C’est l’unité des factures. Un gigawattheure (GWh) en vaut un million.'],
  ['Mégawatt (MW)', 'Une puissance, à un instant donné. Les compteurs comptent des kilowattheures, les centrales se mesurent en mégawatts.'],
  ['Mégawatt-crête (MWc)', 'La puissance de panneaux solaires en plein soleil. Ils la donnent rarement, et jamais la nuit.'],
  ['Pointe', 'Le moment où la demande est la plus forte. Au Mali, le soir vers 22 h.'],
  ['Réseau interconnecté', 'Les villes reliées entre elles par les lignes à haute tension. Les autres sont dites isolées.'],
  ['Coût de revient', 'Toutes les charges d’EDM-SA divisées par les kilowattheures vendus.'],
  ['Énergie non distribuée', 'Ce que les clients auraient consommé si le courant n’avait pas été coupé. C’est une estimation.'],
  ['Délestage', 'Une coupure décidée par l’exploitant, quartier après quartier, quand il n’y a pas assez de courant pour tous.'],
  ['Rendement', 'La part de l’énergie produite qui finit sur une facture.'],
]

export default function Method() {
  return (
    <>
      <PageHeader title="Méthode">
        <p>D’où viennent les chiffres, comment ils sont vérifiés, et ce que ce site ne sait pas.</p>
      </PageHeader>
      <Contents items={[['regles', 'Nos règles'], ['limites', 'Limites'], ['desaccords', 'Désaccords'], ['sources', 'Sources'], ['mots', 'Les mots'], ['erreur', 'Une erreur ?'], ['mentions', 'Mentions']]} />

      <Section id="regles" title="Nos règles">
        <ul className="plain-list large">
          <li>Chaque chiffre porte sa source et, pour un document, sa page. Un clic ouvre le document.</li>
          <li>
            Les additions sont refaites. Les douze mois doivent donner l’année, les centrales et les villes isolées le pays, les charges le
            coût de revient imprimé. Un programme le contrôle à chaque modification.
          </li>
          <li>Ce qui est calculé par notre modèle est écrit comme tel, sur la figure même.</li>
          <li>Quand rien n’est publié, la case reste vide. Elle n’est pas devinée.</li>
          <li>Une centrale n’est dite en service, ou un projet terminé, que si quelqu’un l’a écrit.</li>
        </ul>
      </Section>

      <Section id="limites" title="Limites">
        <ul className="plain-list large">
          <li>
            Les chiffres officiels s’arrêtent à la fin de 2024. EDM-SA a publié ce rapport en janvier 2026 ; celui de 2025 n’est pas paru.
          </li>
          <li>La source principale est l’entreprise elle-même. Le rapport est certifié pour ses comptes, pas pour ses statistiques techniques.</li>
          <li>L’état des projets repose sur la presse et les communiqués. Un silence de la presse n’est pas une preuve d’arrêt.</li>
          <li>Les villages desservis par des opérateurs privés n’apparaissent presque pas : leurs chiffres ne sont pas publics.</li>
          <li>Les limites du modèle du réseau sont décrites sur <Link to="/ingenierie/modele#confiance">sa page</Link>.</li>
        </ul>
      </Section>

      <Section
        id="desaccords"
        title="Là où les sources ne sont pas d’accord"
        intro={<p>La même grandeur, lue dans deux publications. En dessous de 1,5 % d’écart, nous les disons d’accord ; au-delà de 10 %, en désaccord.</p>}
      >
        <DataTable
          label="Même grandeur, deux publications"
          columns={[
            { cle: 'grandeur', titre: 'Grandeur' },
            { cle: 'annee', titre: 'Année' },
            { cle: 'valeur_a', titre: 'Première valeur', decimales: 1 },
            { cle: 'source_a', titre: 'Source' },
            { cle: 'valeur_b', titre: 'Seconde valeur', decimales: 1 },
            { cle: 'source_b', titre: 'Source' },
            { cle: 'unite', titre: 'Unité' },
            { cle: 'verdict', titre: 'Verdict' },
          ]}
          rows={computed.comparaisons}
        />
        <h3>Le rapport d’EDM-SA face à lui-même</h3>
        <DataTable label={conflicts.titre} columns={conflicts.colonnes} rows={conflicts.lignes} />
      </Section>

      <Section id="sources" title="Sources" intro={<p>Toutes ont été ouvertes et lues en décembre 2026.</p>}>
        {KINDS.map(([kind, title]) => {
          const rows = allSources.filter((source) => source.type === kind)
          return rows.length > 0 && (
            <div className="source-group" key={kind}>
              <h3>{title}</h3>
              <ul className="source-list">
                {rows.map((source) => (
                  <li key={source.id}>
                    <a href={source.url}>{source.titre}</a>
                    <span>{source.editeur}{source.date && `, ${source.date.slice(0, 4)}`}. {source.note}</span>
                  </li>
                ))}
              </ul>
            </div>
          )
        })}
      </Section>

      <Section id="mots" title="Les mots">
        <dl className="glossary">
          {WORDS.map(([word, meaning]) => (
            <div key={word}>
              <dt>{word}</dt>
              <dd>{meaning}</dd>
            </div>
          ))}
        </dl>
      </Section>

      <Section id="erreur" title="Vous avez vu une erreur ?">
        <p className="section-intro">
          Dites-le sur <a href={`${REPOSITORY}/issues`}>la page des signalements</a> du dépôt, avec le chiffre et la source qui le
          contredit. Les données sont corrigées dans les fichiers, puis le site, le PDF et les téléchargements suivent.
        </p>
      </Section>

      <Section id="mentions" title="Mentions">
        <ul className="plain-list">
          <li>Malinergy est un projet indépendant, sans lien avec EDM-SA, l’État malien ou un fournisseur.</li>
          <li>Le site ne dépose aucun cookie et ne mesure pas ses visites. L’hébergeur, Vercel, peut garder des journaux techniques.</li>
          <li>Textes et données : CC BY 4.0. Positions des lignes et des villes : contributeurs d’OpenStreetMap, ODbL. Frontières et fleuves : Natural Earth, domaine public.</li>
          <li>Caractères : Source Serif 4 et IBM Plex Sans, licence OFL.</li>
        </ul>
      </Section>
    </>
  )
}
