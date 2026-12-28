import tariffs from '@data/tarifs.json'
import figures from '@data/reperes.json'
import history from '@data/historique.json'
import computed from '../data/calculs.json'
import { BillCalculator } from '../components/BillCalculator.jsx'
import { PriceTable } from '../components/PriceTable.jsx'
import { SolarCalculator } from '../components/SolarCalculator.jsx'
import { Contents, PageHeader, Ref, Section } from '../components/text.jsx'
import { CostItems, Debts, NetResult, PriceVsCost } from '../figures/money.jsx'
import { number, percentChange } from '../lib/format.js'
import { Link } from '../lib/router.jsx'

const first = history.lignes[0]
const latest = history.lignes[history.lignes.length - 1]
const figure = (key) => figures.lignes.find((row) => row.cle === key).valeur

export default function Economy() {
  return (
    <>
      <PageHeader title="Économie">
        <p>
          EDM-SA vend {number(latest.prix_moyen_fcfa)} FCFA un kilowattheure qui lui en coûte {number(latest.cout_revient_fcfa)}. Le reste se
          paie en subventions, en dettes et en coupures.
        </p>
      </PageHeader>
      <Contents items={[['prix', 'Prix et coût'], ['charges', 'Où va l’argent'], ['comptes', 'Résultat et dettes'], ['tarifs', 'Tarifs'], ['facture', 'Calculer une facture'], ['solaire', 'Coût du solaire']]} />

      <Section
        id="prix"
        title="Prix et coût"
        intro={
          <p>
            En vingt ans, le prix moyen a augmenté de {number(percentChange(first.prix_moyen_fcfa, latest.prix_moyen_fcfa))} %. Le coût de
            revient, lui, a pris {number(percentChange(first.cout_revient_fcfa, latest.cout_revient_fcfa))} %.
            L’histoire de cet écart est racontée dans <Link to="/analyses/prix-et-cout">100 francs encaissés, 198 dépensés</Link>.
          </p>
        }
      >
        <PriceVsCost wide />
      </Section>

      <Section
        id="charges"
        title="Où va l’argent"
        intro={
          <p>
            Trois francs sur cinq servent à faire tourner les moteurs ou à acheter du courant ailleurs. Le personnel en représente un sur
            dix.
          </p>
        }
      >
        <CostItems />
      </Section>

      <Section
        id="comptes"
        title="Résultat et dettes"
        intro={
          <p>
            La perte de 2024 est trois fois plus petite que celle de 2023. EDM-SA l’explique surtout par la chute de sa production
            thermique, obtenue aux dépens du service <Ref page="18" />. L’État a versé {number(figure('subvention_2024'))} milliards de FCFA
            dans l’année, soit {number(computed.subvention_par_kwh['2024'])} FCFA par kilowattheure vendu <Ref page="70" />.
          </p>
        }
      >
        <div className="two-columns">
          <NetResult />
          <Debts />
        </div>
      </Section>

      <Section
        id="tarifs"
        title="Tarifs"
        intro={
          <p>
            En basse tension, le prix dépend du compteur et de la quantité. Seul le plus petit compteur, deux fils et cinq ampères, donne
            droit au tarif social.
          </p>
        }
      >
        <PriceTable />
        <p className="after-table">
          S’y ajoutent la location du compteur, la redevance d’éclairage public et {tariffs.tva_pct} % de TVA, sauf sur les cent premiers
          kilowattheures du tarif social. Le détail par compteur est dans <Link to="/donnees/tarifs">le tableau des tarifs</Link>.
        </p>
      </Section>

      <Section id="facture" title="Calculer une facture" intro={<p>Choisissez votre compteur et entrez la consommation du mois.</p>}>
        <BillCalculator />
      </Section>

      <Section
        id="solaire"
        title="Ce que coûte un kilowattheure solaire"
        intro={
          <p>
            Le prix du chantier vient du contrat de Safo, la production de la centrale de Kita. Les quatre autres réglages sont des
            hypothèses : changez-les.
          </p>
        }
      >
        <SolarCalculator />
      </Section>
    </>
  )
}
