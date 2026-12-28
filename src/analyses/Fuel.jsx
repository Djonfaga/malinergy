import { Article } from '../components/Article.jsx'
import { Ref } from '../components/text.jsx'
import model from '../data/modele.json'
import { ServedAndMissing } from '../figures/network.jsx'
import { FiveYears } from '../figures/production.jsx'
import { number } from '../lib/format.js'
import { Link } from '../lib/router.jsx'

const { manque: missing } = model

export default function Fuel() {
  return (
    <Article slug="carburant" sources={[['edm-2024', '12, 18, 34, 35, 38, 46, 66, 76'], ['fmi-2025', '41, 42'], ['rfi-2026'], ['simulation']]}>
      <p>
        En 2024, les clients d’EDM-SA ont reçu moins de six heures de courant par jour <Ref page="18" />. La production et les achats ont
        baissé de 35 % en un an, de 2 838 à 1 843 GWh <Ref page="12" />. Le rapport annuel permet de voir où la baisse s’est faite.
      </p>

      <h2>Les barrages ont tenu</h2>
      <p>
        L’eau a donné 970 GWh, autant qu’en 2023, et le solaire 3 % de plus. Deux sources expliquent tout le recul : les moteurs, avec
        855 GWh de moins, et la Côte d’Ivoire, avec 144 GWh de moins <Ref page="12" />.
      </p>
      <FiveYears />

      <h2>Les moteurs étaient là</h2>
      <p>
        À la fin de 2024, le réseau comptait 498,5 MW de moteurs, un peu plus qu’un an avant <Ref page="12" />. La plus forte demande
        servie de l’année, le 3 février à 22 heures, était de 386 MW <Ref page="35" />. Sur le papier, il y avait donc de quoi produire
        bien davantage. Ces moteurs ont donné 12 % de ce qu’ils auraient produit en tournant toute l’année, contre 31 % en 2023.
      </p>
      <p>
        Deux grandes centrales privées sont restées à l’arrêt : Albatros, 92 MW à Kayes, et BDK, à Kati, qui avait livré 200 GWh l’année
        d’avant. En tout, l’énergie des centrales louées et d’Albatros est passée de 831 à 169 GWh <Ref page="34" />.
      </p>

      <h2>L’argent manquait, donc le fioul</h2>
      <p>
        EDM-SA l’écrit dans son rapport : faute d’argent, elle n’a pas pu fournir assez de combustible à ses centrales et a dû rationner
        ses clients <Ref page="18" />. Elle a brûlé 167 millions de litres, contre 383 en 2023 <Ref page="38" />. À la fin de l’année,
        elle devait 510 milliards de FCFA à ses fournisseurs <Ref page="66" />. Un tiers de la subvention de l’État est allé directement
        à l’achat de gasoil au Niger et en Russie <Ref page="76" />.
      </p>

      <h2>Ce qui n’a pas été servi</h2>
      <p>
        EDM-SA estime à 1 699 GWh l’énergie que ses clients ont demandée sans la recevoir, quatre fois plus qu’en 2023{' '}
        <Ref page="46" />. C’est davantage que ce qu’elle leur a vendu, 1 474 GWh <Ref page="12" />.
      </p>
      <ServedAndMissing />
      <p>
        Ceux qui en avaient les moyens ont acheté un groupe, des panneaux ou des batteries. Ce courant leur revient quatre à cinq fois
        plus cher que celui d’EDM-SA. Les autres sont souvent restés plus de dix-huit heures par jour sans rien <Ref page="18" />. Le FMI,
        de son côté, compte dix à seize heures de coupure par jour <Ref source="fmi-2025" page="41" />.
      </p>

      <h2>Servir tout le monde aurait coûté plus cher encore</h2>
      <p>
        Notre modèle du réseau permet de refaire l’année 2024 avec assez de carburant. Il aurait fallu{' '}
        {number(missing.thermique_necessaire_gwh)} GWh de moteurs au lieu de {number(missing.thermique_produit_gwh)}, donc{' '}
        {number(missing.fioul_millions_litres)} millions de litres de fioul lourd et {number(missing.gasoil_millions_litres)} millions de
        litres de gasoil en plus. La dépense supplémentaire atteint {number(missing.cout_mds)} milliards de FCFA. Les clients, eux, en
        auraient payé {number(missing.ventes_mds)}.
      </p>
      <p>
        Chaque kilowattheure vendu en plus aurait coûté {number(missing.cout_par_kwh_vendu_fcfa)} FCFA de carburant et d’entretien, pour
        100 FCFA de recette. Tant que ce rapport ne change pas, une heure de courant de plus creuse la perte. L’inverse s’est produit en
        2024 : la perte est passée de 180 à 62 milliards pendant que les clients restaient dans le noir <Ref page="18" />. La suite est
        dans <Link to="/analyses/prix-et-cout">100 francs encaissés, 198 dépensés</Link>.
      </p>

      <h2>Depuis</h2>
      <p>
        Le 9 janvier 2026, un reportage de RFI comptait deux à cinq heures de courant par jour à Bamako <Ref source="rfi-2026" />. EDM-SA
        n’a pas encore publié ses chiffres de 2025.
      </p>
    </Article>
  )
}
