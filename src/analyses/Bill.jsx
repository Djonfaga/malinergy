import tariffs from '@data/tarifs.json'
import { DataTable } from '../charts/DataTable.jsx'
import { Article } from '../components/Article.jsx'
import { PriceTable } from '../components/PriceTable.jsx'
import { Ref } from '../components/text.jsx'
import { BillExamples } from '../figures/money.jsx'
import { computeBill } from '../lib/bill.js'
import { number } from '../lib/format.js'
import { Link } from '../lib/router.jsx'

const example = computeBill(tariffs, '2F 10A', 250, 'Bamako')
const small = computeBill(tariffs, '2F 5A', 40, 'Bamako')
const ordinary = computeBill(tariffs, '2F 10A', 40, 'Bamako')
const meter = (name) => tariffs.lignes.find((row) => row.compteur === name)

export default function Bill() {
  return (
    <Article slug="facture" sources={[['edm-simulateur'], ['tarifs-2002', '47 à 49'], ['edm-2024', '13']]}>
      <p>
        Une facture d’électricité en basse tension additionne quatre choses : des kilowattheures, la location du compteur, une redevance
        d’éclairage public et la TVA. Les prix de cette page viennent du simulateur d’EDM-SA, relevés le 28 décembre 2026{' '}
        <Ref source="edm-simulateur" />.
      </p>

      <h2>Le compteur décide du tarif</h2>
      <p>
        Le plus petit compteur, à deux fils et cinq ampères, donne droit au tarif social. Il est noté 2F 5A. Il laisse passer 1,1
        kilovoltampère <Ref source="tarifs-2002" page="48" /> : assez pour des lampes, un ventilateur, un téléviseur et un petit
        réfrigérateur, trop peu pour y ajouter un fer à repasser. Tous les autres compteurs paient le tarif normal.
      </p>
      <PriceTable />

      <h2>Une tranche ne renchérit pas la précédente</h2>
      <p>
        Les kilowattheures du mois remplissent les tranches l’une après l’autre. Le 201e coûte 130 FCFA hors taxes, mais les 200 premiers
        gardent leur prix. Dépasser un seuil de peu coûte donc peu.
      </p>

      <h2>Les frais qui tombent même sans consommer</h2>
      <p>
        La location d’un 2F 5A vaut {meter('2F 5A').location_fcfa} FCFA par mois hors taxes, celle d’un 2F 10A{' '}
        {meter('2F 10A').location_fcfa}. La redevance d’éclairage public ne dépend pas de la consommation non plus : à Bamako,{' '}
        {meter('2F 5A').eclairage_fcfa} et {meter('2F 10A').eclairage_fcfa} FCFA. Elle change d’une ville à l’autre.
      </p>

      <h2>La TVA</h2>
      <p>
        Elle est de {tariffs.tva_pct} %. Elle porte sur les kilowattheures et sur la location, pas sur l’éclairage public. Les cent
        premiers kilowattheures du tarif social en sont dispensés.
      </p>

      <h2>Un exemple</h2>
      <p>Un ménage de Bamako, compteur 2F 10A, a consommé 250 kWh dans le mois.</p>
      <DataTable
        label="Facture de 250 kWh avec un compteur 2F 10A"
        columns={[
          { cle: 'title', titre: 'Ligne' },
          { cle: 'calcul', titre: 'Calcul' },
          { cle: 'net', titre: 'Hors taxes', unite: 'FCFA', decimales: 0 },
          { cle: 'vat', titre: 'TVA', unite: 'FCFA', decimales: 0 },
          { cle: 'gross', titre: 'À payer', unite: 'FCFA', decimales: 0 },
        ]}
        rows={example.lines.map((line) => ({ ...line, calcul: line.quantity === null ? 'par mois' : `${number(line.quantity)} kWh × ${line.price}`, gross: line.net + line.vat }))}
      />
      <p>
        Total : {number(example.total)} FCFA, soit {number(example.perKwh, 1)} FCFA par kilowattheure. Le simulateur d’EDM-SA donne la même
        somme. <Link to="/economie#facture">Le calculateur fait le même détail pour votre compteur</Link>.
      </p>

      <h2>À faible consommation, le petit compteur change tout</h2>
      <p>
        Pour 40 kWh dans le mois, le compteur social donne une facture de {number(small.total)} FCFA. Avec un 2F 10A, la même consommation
        en coûte {number(ordinary.total)}.
      </p>
      <BillExamples />

      <h2>Ce que la facture ne montre pas</h2>
      <p>
        Le kilowattheure vendu en moyenne 100 FCFA en coûte 198 à EDM-SA <Ref page="13" />.{' '}
        <Link to="/analyses/prix-et-cout">Cet article raconte qui paie le reste</Link>. Et les prix ne montent guère : en 2002, la première
        tranche du tarif normal valait 128 FCFA, contre 109 aujourd’hui <Ref source="tarifs-2002" page="47" />.
      </p>
    </Article>
  )
}
