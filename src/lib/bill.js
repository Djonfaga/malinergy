// La facture d'un mois. Même calcul que malinergy/analysis/facture.py, et mêmes cas
// de contrôle : ceux du simulateur d'EDM-SA (tests/js/bill.test.js).

const round = (amount) => Math.floor(amount + 0.5 + 1e-9)

// Sans quantité, le prix est un montant fixe par mois.
function line(title, quantity, price, vatRate) {
  const net = (quantity ?? 1) * price
  return { title, quantity, price, net: round(net), vat: round((net * vatRate) / 100) }
}

export function computeBill(tariffs, meterName, kwh, city = 'Bamako') {
  const meter = tariffs.lignes.find((row) => row.compteur === meterName)
  if (!meter) throw new RangeError(`compteur inconnu : ${meterName}`)
  if (!(kwh >= 0 && kwh < 1_000_000)) throw new RangeError(`consommation impossible : ${kwh}`)

  const vat = tariffs.tva_pct
  const lines = []
  let floor = 0
  for (const step of tariffs.tranches[meter.tarif]) {
    const ceiling = step.jusqua_kwh ?? Infinity
    const quantity = Math.max(0, Math.min(kwh, ceiling) - floor)
    if (quantity > 0) {
      const title = step.jusqua_kwh ? `De ${floor + 1} à ${ceiling} kWh` : `Au-delà de ${floor} kWh`
      lines.push(line(title, quantity, step.prix, step.tva ? vat : 0))
    }
    floor = ceiling
  }
  lines.push(line('Location du compteur', null, meter.location_fcfa, vat))
  lines.push(line('Éclairage public', null, lightingFee(tariffs, meter, city), 0))

  const net = lines.reduce((sum, l) => sum + l.net, 0)
  const tax = lines.reduce((sum, l) => sum + l.vat, 0)
  return { lines, net, vat: tax, total: net + tax, perKwh: kwh > 0 ? (net + tax) / kwh : null }
}

// Les villes dont la redevance d'éclairage est connue pour ce compteur.
export function citiesFor(tariffs, meterName) {
  const elsewhere = tariffs.eclairage_autres_villes
  return ['Bamako', ...(meterName === elsewhere.compteur ? Object.keys(elsewhere.prix) : [])]
}

function lightingFee(tariffs, meter, city) {
  if (city === 'Bamako') return meter.eclairage_fcfa
  if (!citiesFor(tariffs, meter.compteur).includes(city)) throw new RangeError(`redevance inconnue : ${city}`)
  return tariffs.eclairage_autres_villes.prix[city]
}
