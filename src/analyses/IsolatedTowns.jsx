import { Article } from '../components/Article.jsx'
import { Ref } from '../components/text.jsx'
import computed from '../data/calculs.json'
import model from '../data/modele.json'
import { IsolatedOutput, Village } from '../figures/network.jsx'
import { number } from '../lib/format.js'
import { Link } from '../lib/router.jsx'

const towns = computed.villes_isolees
const [diesel, noBattery, battery] = model.village

export default function IsolatedTowns() {
  return (
    <Article slug="villes-isolees" sources={[['edm-2024', '6, 9, 20, 30, 38, 72, 97, 105'], ['simulation'], ['nasa-power']]}>
      <p>
        Mopti, Tombouctou, Gao, Kidal : trente-trois villes et bourgs servis par EDM-SA ne sont pas reliés au réseau malien{' '}
        <Ref page="30" />. Kadiolo et Zégoua reçoivent leur courant de Côte d’Ivoire. Les autres le fabriquent sur place, avec du gasoil.
        Elles comptent ensemble {number(towns.clients)} clients <Ref page="9" />.
      </p>

      <h2>Un quart de courant en moins</h2>
      <p>
        Elles ont produit {number(towns.production_2024_mwh / 1000)} GWh en 2024, contre {number(towns.production_2023_mwh / 1000)} l’année
        d’avant <Ref page="97" />. Mopti en a perdu 46 %, Tombouctou un tiers. Gao avait déjà perdu la moitié du sien en 2023. À Ansongo et
        à Ménaka, il n’est presque rien resté ; à Gossi, rien du tout.
      </p>
      <IsolatedOutput limit={14} />

      <h2>Un tiers de litre par kilowattheure vendu</h2>
      <p>
        Leurs groupes sont petits. Ils brûlent en moyenne 243 grammes de carburant par kilowattheure, contre environ 190 pour la centrale
        de Sirakoro <Ref page="105" />. En comptant ce qui se perd en route, il faut 0,35 litre pour un kilowattheure vendu. Au prix moyen
        payé par EDM-SA en 2024, toutes qualités confondues, cela fait plus de 230 FCFA de carburant pour un kilowattheure facturé une
        centaine <Ref page="38, 72" />.
      </p>

      <h2>Des panneaux qui ne donnent presque rien</h2>
      <p>
        Huit de ces villes ont des panneaux, {number(towns.solaire_kwc / 1000, 1)} MWc en tout <Ref page="30" />. En 2024, le rapport n’en
        compte que 43 MWh, tous à Gourma-Rharous <Ref page="97" />. Avec le rendement de Kita, la même puissance en donnerait cent fois
        plus. À Diéma, à Nara et à Tominian, la colonne du solaire est à zéro depuis 2020 au moins. Une remise en état a été lancée à Diéma{' '}
        <Ref page="20" />.
      </p>

      <h2>Un quart qui n’est pas facturé</h2>
      <p>
        Dans l’ensemble de ces villes, {number(towns.rendement_pct)} % du courant produit finit sur une facture <Ref page="6" />. À Kidal,
        2 % : 6 244 MWh produits, 117 vendus. Le rapport donne le chiffre sans l’expliquer. Ailleurs, un client consomme en moyenne{' '}
        {number(towns.kwh_par_client_et_mois)} kWh par mois.
      </p>

      <h2>Ce que changerait une batterie</h2>
      <p>
        Nous avons calculé un mini-réseau de village avec l’ensoleillement réel de 2024. Le groupe seul brûle{' '}
        {number(diesel.litres_par_kwh, 2)} litre par kilowattheure. Ajouter des panneaux sans batterie fait gagner un peu, mais{' '}
        {noBattery.solaire_perdu_pct} % de leur énergie est perdue : le groupe ne peut pas s’arrêter, ni descendre trop bas. Avec une
        batterie, il s’éteint une partie du temps et la consommation tombe à {number(battery.litres_par_kwh, 2)}.
      </p>
      <Village />

      <h2>Et une ligne ?</h2>
      <p>
        Une liaison à 225 kV de Koutiala à San et Mopti est à l’étude <Ref page="20" />. Ces deux villes font à elles seules 29 % de la
        production des centres isolés. Pour le Nord, aucune ligne n’est annoncée dans le rapport.{' '}
        <Link to="/donnees/villes_isolees">Le détail ville par ville est ici</Link>.
      </p>
    </Article>
  )
}
