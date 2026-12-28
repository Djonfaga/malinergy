import timeline from '@data/chronologie.json'
import institutions from '@data/institutions.json'
import projects from '@data/projets.json'
import { Contents, PageHeader, Ref, Section, SourceLine } from '../components/text.jsx'
import { number } from '../lib/format.js'

export default function Governance() {
  return (
    <>
      <PageHeader title="Gouvernance">
        <p>Qui décide, qui produit, qui paie. Et ce que sont devenues les promesses.</p>
      </PageHeader>
      <Contents items={[['institutions', 'Qui décide quoi'], ['dates', 'Les dates'], ['projets', 'Les grands projets']]} />

      <Section id="institutions" title="Qui décide quoi">
        <ul className="institutions">
          {institutions.lignes.map(({ sigle, nom, role, faits }) => (
            <li key={sigle}>
              <h3>{sigle} <span>{nom}</span></h3>
              <p>{role}</p>
              <ul className="plain-list">
                {faits.map(({ texte, source, page }) => (
                  <li key={texte}>{texte} <Ref source={source} page={page} /></li>
                ))}
              </ul>
            </li>
          ))}
        </ul>
      </Section>

      <Section id="dates" title="Les dates" intro={<p>{timeline.resume}</p>}>
        <ol className="timeline">
          {timeline.lignes.map(({ date, titre, texte, source, page }) => (
            <li key={date + titre}>
              <p className="timeline-date">{date}</p>
              <div>
                <h3>{titre}</h3>
                <p>{texte} <Ref source={source} page={page} /></p>
              </div>
            </li>
          ))}
        </ol>
      </Section>

      <Section
        id="projets"
        title="Les grands projets"
        intro={<p>L’avancement est celui qu’EDM-SA déclare à la fin de 2024 <Ref page={projects.pages} />. Les nouvelles qui ont suivi sont en dessous.</p>}
      >
        <ul className="projects">
          {projects.lignes.map((row) => (
            <li key={row.projet}>
              <div className="project-head">
                <h3>{row.projet}</h3>
                <p className="project-progress">
                  {row.avancement_fin_2024_pct === null ? 'avancement non publié' : `${number(row.avancement_fin_2024_pct)}\u00a0%`}
                </p>
              </div>
              {row.avancement_fin_2024_pct !== null && (
                <div className="progress" aria-hidden="true"><span style={{ width: `${row.avancement_fin_2024_pct}%` }} /></div>
              )}
              <p>{row.contenu}</p>
              {row.precision && <p className="hint">{row.precision}</p>}
              {row.depuis && <p>{row.depuis} {row.source_depuis && <Ref source={row.source_depuis} />}</p>}
            </li>
          ))}
        </ul>
        <SourceLine sources={[['edm-2024', projects.pages]]} table="projets" />
      </Section>
    </>
  )
}
