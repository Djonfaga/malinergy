import solar from '@data/centrales_solaires.json'
import { DataTable } from '../charts/DataTable.jsx'
import { Article } from '../components/Article.jsx'
import { Ref } from '../components/text.jsx'
import computed from '../data/calculs.json'
import model from '../data/modele.json'
import { Frequency, Hosting } from '../figures/network.jsx'
import { number } from '../lib/format.js'
import { Link } from '../lib/router.jsx'

const planned = solar.lignes.reduce((sum, row) => sum + row.puissance_mwc, 0)
const { cout_fcfa: cost, carburant_fcfa: fuel, hypotheses } = computed.solaire
const ratio = (name) => number(model.raccordements.find((row) => row.centrale.startsWith(name)).rapport, 1)
const [without, withReserve] = model.frequence.slice(-2)

export default function SolarPlants() {
  return (
    <Article
      slug="centrales-solaires"
      sources={[['edm-2024', '34, 35, 72, 94'], ['safo-2026'], ['sanankoroba-2024'], ['tiakadougou-2024'], ['wikipedia-kita'], ['wikipedia-segou'], ['wikipedia-sikasso'], ['irena-2025'], ['simulation']]}
    >
      <p>
        Six grandes centrales solaires sont annoncées au Mali depuis 2015, {number(planned)} MWc en tout. Une seule livre du courant.
      </p>
      <DataTable
        label="Les six centrales solaires"
        columns={solar.colonnes.filter(({ cle }) => ['centrale', 'puissance_mwc', 'etat', 'detail'].includes(cle))}
        rows={solar.lignes}
      />

      <h2>Kita, cinquante mégawatts depuis 2020</h2>
      <p>
        La centrale d’Akuo et de Pash Global a livré 82,5 GWh en 2024 <Ref page="94" />, près de 5 % de l’électricité du réseau{' '}
        <Ref page="34" />. Chaque kilowatt-crête y a produit 1 650 kWh dans l’année. Pour en faire autant, des moteurs auraient brûlé
        13,6 milliards de FCFA de carburant.
      </p>

      <h2>Les chantiers prennent du retard</h2>
      <p>
        Le 24 décembre 2026, le Conseil des ministres a porté le délai de la première phase de Safo de 24 à 34 mois, sans donner de
        nouvelle date <Ref source="safo-2026" />. À Sanankoroba et à Tiakadougou-Dialakoro, les premières pierres ont été posées en mai et
        juin 2024, pour douze mois de travaux. Nous n’avons trouvé aucune annonce de mise en service. À Ségou et à Sikasso, rien n’a été
        construit.
      </p>

      <h2>Un kilowattheure à {number(cost)} francs</h2>
      <p>
        Le contrat de Safo revient à {number(hypotheses.cout_wc)} FCFA par watt-crête, batteries comprises, soit un euro. Avec la production
        de Kita, un emprunt à {hypotheses.taux_pct} % et vingt-cinq ans de service, le kilowattheure solaire coûte environ {number(cost)}{' '}
        FCFA. Le seul carburant d’un kilowattheure de moteur en coûtait {number(fuel)} en 2024 <Ref page="72" />. Le taux et la durée sont
        nos hypothèses : <Link to="/economie#solaire">le calculateur permet d’en essayer d’autres</Link>.
      </p>
      <p>
        Le prix de Safo n’a rien d’exceptionnellement bas. En 2024, une grande centrale coûtait en moyenne 691 dollars par kilowatt dans
        le monde, sans batteries <Ref source="irena-2025" />.
      </p>

      <h2>À 22 heures, rien</h2>
      <p>
        La pointe de 2024 a eu lieu un 3 février à 22 heures. Kita n’y a pas contribué <Ref page="35" />. Pour porter le soleil jusqu’au
        soir, il faut des batteries, et beaucoup : les 25 MWh prévus à Safo tiennent une demi-heure à 50 MW.
      </p>

      <h2>Le réseau n’a pas de la place partout</h2>
      <p>
        Une centrale ne peut livrer que ce que sa ligne emporte. D’après notre modèle, on pourrait raccorder 78 MW à Sikasso sur la ligne à
        225 kV, mais 25 MW seulement sur le réseau à 33 kV de la ville.
      </p>
      <Hosting />
      <p>
        Il faut aussi un réseau assez fort pour tenir la tension quand un nuage passe. On le mesure en comparant la puissance de
        court-circuit du poste à celle de la centrale. En dessous de 3, le réglage devient délicat. Le rapport serait de{' '}
        {ratio('Sikasso')} à Sikasso et de {ratio('Ségou')} à Ségou.
      </p>

      <h2>Garder un peu de soleil en réserve</h2>
      <p>
        À midi, le solaire prend la place de moteurs dont la masse, en tournant, amortit les chocs. Avec 250 MW de panneaux et la perte
        soudaine de la ligne de l’ouest, les automates couperaient {number(without.coupe_mw)} MW de clients. Si les panneaux gardent un
        dixième de leur puissance de côté et la rendent en une fraction de seconde, ils n’en couperaient plus que{' '}
        {number(withReserve.coupe_mw)}.
      </p>
      <Frequency title="La même panne, avec et sans réserve" traces={['ligne_solaire', 'ligne_solaire_reserve']} />
    </Article>
  )
}
