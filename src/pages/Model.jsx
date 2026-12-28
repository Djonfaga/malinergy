import model from '../data/modele.json'
import { DataTable } from '../charts/DataTable.jsx'
import { Callout, Contents, PageHeader, Section } from '../components/text.jsx'
import { Frequency, Hosting, KitaMonths, Village } from '../figures/network.jsx'
import { REPOSITORY } from '../components/Layout.jsx'
import { number } from '../lib/format.js'
import { Link } from '../lib/router.jsx'

const TOOLS = [
  { name: 'pandapower', licence: 'libre', url: 'https://www.pandapower.org/', use: 'Le réseau en régime établi : tensions, charges des lignes, pannes, place pour le solaire.', state: 'Calculé.' },
  { name: 'PyPSA', licence: 'libre', url: 'https://pypsa.org/', use: 'L’année 2024 heure par heure : quelle centrale produit, ce qui manque et ce que cela coûte.', state: 'Calculé.' },
  { name: 'pandapipes', licence: 'libre', url: 'https://www.pandapipes.org/', use: 'L’eau de Bamako, dont le pompage suit le courant, et une étude sur l’hydrogène.', state: 'Calculé, sur un réseau d’eau imaginaire.' },
  { name: 'OpenModelica', licence: 'libre', url: 'https://openmodelica.org/', use: 'La fréquence dans les secondes qui suivent une panne, et le mini-réseau d’un village.', state: `Les fichiers Modelica ont été compilés et lancés avec ${model.controles.compilateur_modelica} ; pas avec OpenModelica même.` },
  { name: 'Simscape Electrical', licence: 'commercial', url: 'https://www.mathworks.com/products/simscape-electrical.html', use: 'Les onduleurs solaires sur un réseau faible.', state: `Lancé dans MATLAB R2026a : ${model.controles.cas_simscape} cas, tous d’accord avec la version Python.` },
  { name: 'PowerFactory', licence: 'commercial', url: 'https://www.digsilent.de/en/powerfactory.html', use: 'Le logiciel des exploitants de réseau. Le modèle s’exporte dans son format.', state: 'Fichier écrit et relu, jamais ouvert dans PowerFactory, faute de licence.' },
]

const CASES = { dry_peak: 'Soir d’avril', wet_peak: 'Soir d’octobre', solar_noon: 'Midi d’avril', night_min: 'Nuit d’août' }
const outages = model.pannes.filter((row) => row.effet !== 'sans effet')
const count = (effect) => model.pannes.filter((row) => row.effet === effect).length
const biggest = outages.reduce((worst, row) => (row.non_servi_mw > worst.non_servi_mw ? row : worst))

export default function Model() {
  return (
    <>
      <PageHeader kicker={<Link to="/ingenierie">Ingénierie</Link>} title="Le modèle du réseau">
        <p>
          Trente et un postes, trente-cinq lignes, vingt-trois centrales. Avec eux, on peut poser au réseau malien des questions que
          personne n’a envie d’essayer pour de vrai.
        </p>
      </PageHeader>
      <Contents items={[['pannes', 'Une panne à la fois'], ['frequence', 'Les premières secondes'], ['accueil', 'La place du solaire'], ['village', 'Un village'], ['confiance', 'Peut-on s’y fier'], ['outils', 'Les six outils']]} />

      <div className="wrap">
        <Callout title="Calculé, pas mesuré">
          <p>
            Tout ce qui suit sort d’un calcul. Les tracés des lignes viennent d’OpenStreetMap, les productions et les ventes du rapport
            d’EDM-SA. Quand rien n’est publié, comme la taille des transformateurs ou l’inertie des machines, nous avons estimé, et c’est
            écrit à côté de chaque valeur dans le code.
          </p>
        </Callout>
      </div>

      <Section
        id="pannes"
        title="Une panne à la fois"
        intro={
          <p>
            On retire une ligne ou un transformateur, un soir d’avril, et on regarde. Sur {model.pannes.length} essais, {count('sans effet')}{' '}
            passent inaperçus et {count('clients coupés')} coupent des clients. Le plus grave est la perte de{' '}
            {biggest.nom} : {number(biggest.non_servi_mw)} MW ne peuvent plus être servis. L’essai sans solution stable ne veut pas dire que
            tout s’éteint, seulement que le calcul n’en trouve pas.
          </p>
        }
      >
        <DataTable
          label="Pannes qui ont un effet"
          sortable
          columns={[
            { cle: 'nom', titre: 'Élément perdu' },
            { cle: 'non_servi_mw', titre: 'Non servi', unite: 'MW', decimales: 0 },
            { cle: 'effet', titre: 'Effet' },
            { cle: 'tension_min_pct', titre: 'Tension la plus basse', unite: '% de la normale', decimales: 1 },
            { cle: 'charge_max_pct', titre: 'Charge la plus haute', unite: '%', decimales: 0 },
          ]}
          rows={outages}
        />
        <h3>Avant toute panne</h3>
        <p className="section-intro">
          À Koulikoro, au bout d’une longue ligne, la tension descend à 92 % de la normale. Le soir d’octobre, quand Manantali donne
          beaucoup, il manque {model.cas.find((row) => row.cas === 'wet_peak').reactif_manquant_mvar} Mvar de puissance réactive pour
          soutenir les tensions.
        </p>
        <DataTable
          label="Quatre moments de l’année"
          columns={[
            { cle: 'moment', titre: 'Moment' },
            { cle: 'demande_mw', titre: 'Demande', unite: 'MW', decimales: 0 },
            { cle: 'pertes_pct', titre: 'Pertes sur les lignes', unite: '%', decimales: 1 },
            { cle: 'tension_min_pct', titre: 'Tension la plus basse', unite: '% de la normale', decimales: 1 },
            { cle: 'poste', titre: 'Où' },
          ]}
          rows={model.cas.map((row) => ({ ...row, moment: CASES[row.cas] }))}
        />
      </Section>

      <Section
        id="frequence"
        title="Les premières secondes"
        intro={
          <p>
            Quand une source disparaît, les machines ralentissent et la fréquence tombe. À 49 Hz, des relais commencent à couper des
            quartiers entiers pour sauver le reste. Avec beaucoup de solaire et peu de moteurs, la chute va plus vite ; si les panneaux
            gardent un dixième de leur puissance en réserve, les coupures passent de {model.frequence[5].coupe_mw} à{' '}
            {model.frequence[6].coupe_mw} MW.
          </p>
        }
      >
        <Frequency wide title="Quatre pannes, quatre chutes" traces={['moteur', 'ligne', 'ligne_solaire', 'ligne_solaire_reserve']} />
      </Section>

      <Section
        id="accueil"
        title="La place du solaire"
        intro={
          <p>
            On ajoute du solaire à un seul poste, à l’heure où le pays consomme le moins, jusqu’à ce qu’une ligne sature ou que la
            tension monte trop. C’est le cas le plus sévère. À Sikasso, la place est trois fois plus grande à 225 kV qu’à 33 kV.
          </p>
        }
      >
        <Hosting />
        <p className="after-table">
          Une centrale a aussi besoin d’un réseau assez fort pour s’y accrocher. L’indicateur habituel compare la puissance de
          court-circuit du poste à celle de la centrale : sous 3, le réglage devient délicat. Il vaut{' '}
          {model.raccordements.map((row, index) => (
            <span key={row.centrale}>{index > 0 && ', '}{number(row.rapport, 1)} à {row.centrale.split(' (')[0].split(',')[0]}</span>
          ))}. Kita fonctionne sans difficulté connue.
        </p>
      </Section>

      <Section
        id="village"
        title="Un village et son mini-réseau"
        intro={
          <p>
            Un groupe, des panneaux, une batterie : dans quel ordre investir ? Sans batterie, {model.village[1].solaire_perdu_pct} % de
            l’énergie solaire est perdue, parce que le groupe doit continuer à tourner. Avec elle, la consommation de gasoil est divisée
            par deux.
          </p>
        }
      >
        <Village />
      </Section>

      <Section
        id="confiance"
        title="Peut-on s’y fier ?"
        intro={
          <p>
            Là où une mesure existe, on compare. À Kita, la production calculée de l’année est à moins de 1 % de la production mesurée,
            mais les mois s’écartent jusqu’à 17 %. Les pertes du réseau et la pointe sont calées sur le rapport d’EDM-SA. Les pannes et les
            fréquences, elles, ne peuvent être comparées à rien : aucun relevé n’est public.
          </p>
        }
      >
        <KitaMonths />
        <ul className="plain-list">
          <li>Les barrages produisent chaque mois leur moyenne mensuelle ; les jours de crue ou d’étiage n’y sont pas.</li>
          <li>Le manque d’électricité est l’estimation d’EDM-SA, répartie par notre modèle.</li>
          <li>Transformateurs, condensateurs et réglages des relais sont en partie estimés.</li>
          <li>Le réseau d’eau de Bamako et le village sont des exemples, pas des relevés.</li>
        </ul>
      </Section>

      <Section id="outils" title="Les six outils" intro={<p>Quatre sont libres : chacun peut refaire les calculs sans rien payer.</p>}>
        <ul className="tool-list">
          {TOOLS.map(({ name, licence, url, use, state }) => (
            <li key={name}>
              <h3><a href={url}>{name}</a> <span className="tag">{licence}</span></h3>
              <p>{use}</p>
              <p className="hint">{state}</p>
            </li>
          ))}
        </ul>
        <p className="after-table">
          Le code, les hypothèses et tous les résultats sont dans le dossier <a href={`${REPOSITORY}/tree/main/simulation`}>simulation</a> du
          dépôt.
        </p>
      </Section>
    </>
  )
}
