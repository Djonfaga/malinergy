import plants from '@data/centrales.json'
import figures from '@data/reperes.json'
import isolated from '@data/villes_isolees.json'
import solar from '@data/centrales_solaires.json'
import computed from '../data/calculs.json'
import network from '../data/reseau.json'
import { DataTable } from '../charts/DataTable.jsx'
import { Figure } from '../charts/Figure.jsx'
import { GridMap, MAP_LEGEND } from '../charts/GridMap.jsx'
import { Contents, PageHeader, Ref, Section, SourceLine } from '../components/text.jsx'
import { Access, IsolatedOutput, Outages } from '../figures/network.jsx'
import { EveningPeak, FiveYears, LossSteps, MonthByMonth, PlantOutput } from '../figures/production.jsx'
import { number } from '../lib/format.js'
import { Link } from '../lib/router.jsx'

const figure = (key) => figures.lignes.find((row) => row.cle === key).valeur
const capacity = plants.lignes.reduce((sum, row) => sum + row.puissance_mw, 0)
const thermal = plants.lignes.filter((row) => row.source_energie === 'thermique').reduce((sum, row) => sum + row.puissance_mw, 0)
const towns = computed.villes_isolees

export default function Engineering() {
  return (
    <>
      <PageHeader title="Ingénierie">
        <p>Les lignes, les centrales, ce qu’elles donnent et ce qui se perd en route. État à la fin de 2024, sauf mention contraire.</p>
      </PageHeader>
      <Contents items={[['reseau', 'Carte'], ['production', 'Production'], ['centrales', 'Centrales'], ['pointe', 'Pointe du soir'], ['pertes', 'Pertes'], ['coupures', 'Coupures'], ['villes', 'Villes isolées'], ['solaire', 'Solaire'], ['modele', 'Modèle']]} />

      <Section
        id="reseau"
        title="La carte du réseau"
        intro={
          <p>
            Une seule ligne à 225 kV amène à Bamako le courant des barrages du fleuve Sénégal. Une autre vient de Côte d’Ivoire par
            Sikasso et Ségou. Au nord de Niono, il n’y a plus de réseau : chaque ville a ses groupes.
          </p>
        }
      >
        <Figure
          wide
          title="Lignes, centrales et villes isolées"
          subtitle="Survolez ou touchez un point pour voir ses chiffres"
          legend={MAP_LEGEND}
          columns={[{ cle: 'nom', titre: 'Ligne' }, { cle: 'tension_kv', titre: 'Tension', unite: 'kV', decimales: 0 }, { cle: 'longueur_km', titre: 'Longueur', unite: 'km', decimales: 0 }, { cle: 'circuits', titre: 'Circuits', decimales: 0 }, { cle: 'en_service', titre: 'En service' }]}
          rows={network.lignes}
          source={<SourceLine sources={[['openstreetmap'], ['edm-2024', '92, 120'], ['natural-earth']]} note="Les tracés sont simplifiés." />}
        >
          <GridMap views={['grid', 'country', 'bamako']} label="Carte du réseau électrique malien." />
        </Figure>
      </Section>

      <Section
        id="production"
        title="D’où vient le courant"
        intro={
          <p>
            Les barrages ont donné autant en 2024 qu’en 2023. Tout le reste a reculé : les moteurs, qui manquaient de carburant, et les
            achats à la Côte d’Ivoire, dont le contrat est passé de 100 MW en 2021 à 10 MW en 2024 <Ref page="12" />.
          </p>
        }
      >
        <div className="two-columns">
          <FiveYears />
          <MonthByMonth />
        </div>
      </Section>

      <Section
        id="centrales"
        title="Les centrales"
        intro={
          <p>
            Le réseau compte {number(capacity)} MW de puissance, achats et panneaux compris, dont {number(thermal)} MW de moteurs. Deux
            grandes centrales privées, Albatros à Kayes et BDK à Kati, n’ont rien produit en 2024.
          </p>
        }
      >
        <PlantOutput />
      </Section>

      <Section
        id="pointe"
        title="La pointe du soir"
        intro={
          <p>
            La demande culmine à la nuit tombée, quand le solaire ne donne plus rien. Ce soir-là, un tiers de la puissance venait des
            barrages du fleuve Sénégal, par une seule ligne.
          </p>
        }
      >
        <EveningPeak />
      </Section>

      <Section
        id="pertes"
        title="Les pertes"
        intro={
          <p>
            Un kilowattheure sur cinq n’arrive jamais sur une facture. Une part chauffe les fils ; le reste est perdu ou consommé sans
            être payé, dans les quartiers.
          </p>
        }
      >
        <LossSteps />
      </Section>

      <Section
        id="coupures"
        title="Les coupures"
        intro={
          <p>
            L’énergie demandée et non fournie a atteint {number(figure('non_distribuee_2024'))} GWh en 2024, plus que les ventes de l’année.
            Le contrat de concession en tolère {number(figure('non_distribuee_contrat'), 1)} % <Ref page="46" />.
          </p>
        }
      >
        <Outages />
      </Section>

      <Section
        id="villes"
        title="Les villes isolées et l’accès"
        intro={
          <p>
            {number(isolated.lignes.reduce((sum, row) => sum + row.clients, 0))} clients vivent dans trente-trois villes sans ligne qui les
            relie au pays. Elles ont produit {number(towns.production_2024_mwh / 1000)} GWh en 2024. Leur histoire est dans{' '}
            <Link to="/analyses/villes-isolees">Trente-trois villes hors du réseau</Link>.
          </p>
        }
      >
        <div className="two-columns">
          <IsolatedOutput limit={10} />
          <Access />
        </div>
      </Section>

      <Section
        id="solaire"
        title="Les centrales solaires"
        intro={<p>Une centrale n’est dite en service que si une source le confirme. État au 28 décembre 2026.</p>}
      >
        <DataTable
          label="Centrales solaires"
          columns={solar.colonnes.filter(({ cle }) => ['centrale', 'puissance_mwc', 'stockage_mwh', 'etat', 'detail', 'source'].includes(cle))}
          rows={solar.lignes}
        />
        <p className="after-table">
          Voir aussi <Link to="/analyses/centrales-solaires">Six centrales solaires, une seule qui tourne</Link>.
        </p>
      </Section>

      <Section
        id="modele"
        title="Le modèle du réseau"
        intro={
          <p>
            Que se passe-t-il si une ligne tombe ? Combien de solaire tient à Sikasso ? Personne ne publie ces réponses pour le Mali. Nous
            les calculons avec un modèle ouvert, à partir des mêmes données que cette page.
          </p>
        }
      >
        <p className="actions"><Link className="button" to="/ingenierie/modele">Voir le modèle et ses résultats</Link></p>
      </Section>
    </>
  )
}
