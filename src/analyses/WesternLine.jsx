import { Article } from '../components/Article.jsx'
import { Callout, Ref } from '../components/text.jsx'
import model from '../data/modele.json'
import { Frequency } from '../figures/network.jsx'
import { number } from '../lib/format.js'
import { Link } from '../lib/router.jsx'

const [engine, , april, october] = model.frequence
const worst = model.pannes.find((row) => row.nom.startsWith('Manantali – Kita'))
const demand = model.cas.find((row) => row.cas === 'dry_peak').demande_mw

export default function WesternLine() {
  return (
    <Article slug="ligne-manantali" sources={[['edm-2024', '29, 33, 47'], ['bad-guinee-mali-2025'], ['bad-boucle-nord-2025'], ['simulation'], ['openstreetmap']]}>
      <p>
        En 2024, les barrages de Manantali, Félou et Gouina ont fourni 801 GWh, 47 % du courant du réseau malien. En 2023, c’était 30 %{' '}
        <Ref page="33" />. Tout arrive par une ligne à 225 kV d’un seul circuit : 119 kilomètres de Manantali à Kita, 182 de plus jusqu’au
        poste de Kodialani, à l’ouest de Bamako.
      </p>
      <Callout title="Un calcul, pas un récit">
        <p>
          Cet article décrit ce que donne un modèle du réseau. Nous n’avons trouvé aucun enregistrement public d’une vraie panne de cette
          ligne.
        </p>
      </Callout>

      <h2>La première seconde</h2>
      <p>
        Prenons un soir d’avril, à l’heure de pointe. La ligne apporte {number(april.perdu_mw)} MW. Quand elle s’ouvre, les machines qui
        restent doivent fournir d’un coup ce qui manque, et elles ralentissent. La fréquence perd {number(Math.abs(april.chute_hz_s))} Hz
        par seconde. En trois dixièmes de seconde, elle passe sous 49 Hz, et des relais commencent à couper des quartiers. Elle descend
        jusqu’à {number(april.minimum_hz, 1)} Hz avant de remonter. À ce moment, {number(april.coupe_mw)} MW de clients sont éteints.
        Personne n’a rien décidé : ce sont des automates.
      </p>
      <Frequency title="Deux pannes, le même soir d’avril" traces={['moteur', 'ligne']} />
      <p>
        L’arrêt d’un moteur de {number(engine.perdu_mw, 1)} MW, lui, passe inaperçu. En octobre, après la saison des pluies, la ligne porte
        davantage : {number(october.perdu_mw)} MW. La même panne fait alors tomber la fréquence à {number(october.minimum_hz, 1)} Hz et
        coupe {number(october.coupe_mw)} MW.
      </p>

      <h2>Les heures suivantes</h2>
      <p>
        Une fois la fréquence rétablie, l’énergie des barrages manque toujours. Même en poussant à fond tous les moteurs disponibles,{' '}
        {number(worst.non_servi_mw)} MW ne peuvent pas être servis tant que la ligne est ouverte, {number((100 * worst.non_servi_mw) / demand)} %
        de la demande de ce soir-là. Nous avons essayé {model.pannes.length} pannes ; de toutes celles que le modèle sait résoudre, c’est la plus grave.{' '}
        <Link to="/ingenierie/modele#pannes">Les autres sont dans ce tableau</Link>.
      </p>

      <h2>Ce qui changerait la donne</h2>
      <ul className="plain-list">
        <li>
          La ligne de Guinée, en double circuit, amènerait du courant par le sud. Elle était avancée à 55 % à la fin de 2024{' '}
          <Ref page="47" /> ; les travaux côté guinéen sont prévus jusqu’en décembre 2028 <Ref source="bad-guinee-mali-2025" />.
        </li>
        <li>
          La boucle Nord partagerait la charge entre plusieurs postes autour de Bamako. Son financement a été approuvé en novembre 2025{' '}
          <Ref source="bad-boucle-nord-2025" />.
        </li>
        <li>
          Des batteries répondent en une fraction de seconde, donc avant les relais. Un projet régional en prévoit 80 MWh à Sirakoro{' '}
          <Ref page="47" />.
        </li>
        <li>
          Des centrales solaires qui gardent un dixième de leur puissance en réserve aident aussi, mais{' '}
          <Link to="/analyses/centrales-solaires">seulement le jour</Link>.
        </li>
      </ul>

      <h2>Ce que ce calcul ne sait pas</h2>
      <p>
        L’inertie des machines et le réglage des relais ne sont pas publiés ; nous les avons estimés. Une vraie panne peut être plus douce
        ou plus dure. Les quatre courbes ont été calculées deux fois, en Python et en Modelica, et les deux versions s’accordent à un
        ou deux millièmes de hertz. Cela écarte une faute de calcul, pas une mauvaise estimation.
      </p>
    </Article>
  )
}
