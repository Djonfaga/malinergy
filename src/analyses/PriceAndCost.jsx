import { Article } from '../components/Article.jsx'
import { Ref } from '../components/text.jsx'
import computed from '../data/calculs.json'
import { CostItems, Debts, NetResult, PriceVsCost } from '../figures/money.jsx'
import { number } from '../lib/format.js'
import { Link } from '../lib/router.jsx'

export default function PriceAndCost() {
  return (
    <Article slug="prix-et-cout" sources={[['edm-2024', '12, 13, 18, 19, 64 à 66, 70, 72 à 76, 148, 149'], ['tarifs-2002', '47'], ['ministre-2021'], ['sogem-dette-2025']]}>
      <p>
        En 2024, EDM-SA a vendu le kilowattheure 100 FCFA en moyenne, hors taxes. Il lui en a coûté 198 <Ref page="13" />.
      </p>

      <h2>L’écart date de 2019</h2>
      <p>
        De 2004 à 2018, il manquait entre 16 et 50 FCFA par kilowattheure selon les années. L’écart a doublé en 2019, puis encore doublé en
        2022 <Ref page="148, 149" />.
      </p>
      <PriceVsCost />

      <h2>Cette année-là, l’eau a manqué</h2>
      <p>
        En 2018, les barrages avaient donné 1 197 GWh, plus de la moitié de l’électricité du pays. En 2019, ils en ont donné 762, moins du
        tiers. Les moteurs et les importations ont pris le relais, et la demande continuait de monter <Ref page="149" />. Un
        kilowattheure de moteur demande à lui seul {number(computed.solaire.carburant_fcfa)} FCFA de carburant <Ref page="72" />. En 2021,
        le ministre de l’Énergie donnait les prix d’achat : 45 FCFA pour le courant de Manantali, 65 pour celui de Côte d’Ivoire{' '}
        <Ref source="ministre-2021" />.
      </p>
      <p>
        L’ouverture du barrage de Gouina, en 2022, a ramené l’hydraulique à 970 GWh. Mais les ventes avaient grandi plus vite : en 2023,
        les barrages ne couvraient plus que 34 % de la production.
      </p>

      <h2>Le carburant, d’abord</h2>
      <CostItems />
      <p>
        Le combustible et l’électricité achetée prennent 125 francs sur 198. Le personnel en prend 19. Même sans salaires, sans impôts et
        sans intérêts, le kilowattheure coûterait encore plus qu’il ne rapporte.
      </p>

      <h2>Le prix a peu bougé</h2>
      <p>
        Le prix moyen a gagné 14 FCFA en vingt ans. Et le tarif des ménages est plus bas qu’en janvier 2002 : les 200 premiers
        kilowattheures d’un compteur ordinaire coûtaient alors 128 FCFA l’un, hors taxes <Ref source="tarifs-2002" page="47" />. Ils en
        coûtent 109 aujourd’hui. <Link to="/donnees/tarifs_2002">Les deux grilles sont côte à côte ici</Link>. EDM-SA demande une révision
        qui tienne compte des moyens de chaque client <Ref page="19" />.
      </p>

      <h2>Qui paie la différence</h2>
      <p>
        L’État, d’abord. Il a versé 60 milliards de FCFA de subvention en 2024, soit {number(computed.subvention_par_kwh['2024'])} FCFA par
        kilowattheure vendu <Ref page="70" />.
      </p>
      <p>
        Les créanciers, ensuite. À la fin de 2024, EDM-SA devait 510 milliards à ses fournisseurs, 370 à ses banques et autres prêteurs,
        124 au fisc <Ref page="64 à 66" />. En avril 2024, 241 milliards de dette bancaire ont été étalés sur dix ans ; les
        remboursements devaient reprendre en juin 2025 <Ref page="19" />. Au printemps 2025, la société des barrages de Manantali
        réclamait à son tour 94 millions de dollars d’impayés <Ref source="sogem-dette-2025" />.
      </p>
      <Debts />
      <p>
        Les clients, enfin, par les coupures. Un kilowattheure qui n’est pas produit ne coûte rien à EDM-SA. Sa perte est passée de 180 à
        62 milliards l’année où elle a le moins servi, et elle attribue elle-même cette amélioration à la baisse de sa production
        thermique <Ref page="18" />.
      </p>
      <NetResult />

      <h2>Ce qui ferait baisser le coût</h2>
      <ul className="plain-list">
        <li>
          Brûler moins. Avec le prix du chantier de Safo, un kilowattheure solaire reviendrait à environ{' '}
          {number(computed.solaire.cout_fcfa)} FCFA. <Link to="/analyses/centrales-solaires">Il a ses limites</Link>.
        </li>
        <li>
          Perdre moins. Un kilowattheure sur cinq n’est pas facturé <Ref page="13" />. Un point de pertes en moins rapporterait 1,8 milliard
          de FCFA par an au prix actuel.
        </li>
        <li>
          Acheter moins cher. Une ligne vers la Guinée était construite à 55 % à la fin de 2024 <Ref page="47" />.
        </li>
      </ul>
    </Article>
  )
}
