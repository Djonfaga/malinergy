import { useId, useState } from 'react'
import tariffs from '@data/tarifs.json'
import { citiesFor, computeBill } from '../lib/bill.js'
import { number, readNumber } from '../lib/format.js'
import { SourceLine } from './text.jsx'

const MAX = 5000

// « 2F 10A » : deux fils, dix ampères.
function describe(meter) {
  const [, wires, amperes] = meter.match(/(\d)F (\d+)A/)
  return `${meter}, ${wires} fils, ${amperes} ampères`
}

export function BillCalculator() {
  const id = useId()
  const [meter, setMeter] = useState('2F 10A')
  const [text, setText] = useState('250')
  const [city, setCity] = useState('Bamako')

  const cities = citiesFor(tariffs, meter)
  const kwh = readNumber(text)
  const valid = kwh >= 0 && kwh <= MAX
  const bill = valid ? computeBill(tariffs, meter, kwh, cities.includes(city) ? city : 'Bamako') : null

  return (
    <div className="calculator">
      <form className="calculator-form" onSubmit={(event) => event.preventDefault()}>
        <label htmlFor={`${id}-meter`}>Compteur</label>
        <select id={`${id}-meter`} value={meter} onChange={(event) => setMeter(event.target.value)}>
          {tariffs.lignes.map((row) => <option key={row.compteur} value={row.compteur}>{describe(row.compteur)}</option>)}
        </select>

        <label htmlFor={`${id}-kwh`}>Consommation du mois, en kWh</label>
        <input id={`${id}-kwh`} type="text" inputMode="decimal" value={text} aria-invalid={!valid} aria-describedby={`${id}-help`} onChange={(event) => setText(event.target.value)} />
        <input type="range" min="0" max="800" step="5" value={valid ? Math.min(kwh, 800) : 0} aria-label="Consommation du mois, en kWh" onChange={(event) => setText(event.target.value)} />
        <p id={`${id}-help`} className="hint">
          {valid ? 'Elle se lit sur le compteur : le chiffre du jour moins celui du mois dernier.' : `Un nombre entre 0 et ${number(MAX)}.`}
        </p>

        {cities.length > 1 && (
          <>
            <label htmlFor={`${id}-city`}>Ville</label>
            <select id={`${id}-city`} value={city} onChange={(event) => setCity(event.target.value)}>
              {cities.map((name) => <option key={name}>{name}</option>)}
            </select>
          </>
        )}
      </form>

      <div className="calculator-result" aria-live="polite">
        {bill && (
          <>
            <p className="result-label">À payer</p>
            <p className="result-value">{number(bill.total)} <span>FCFA</span></p>
            {bill.perKwh !== null && <p className="result-note">soit {number(bill.perKwh, 1)} FCFA par kilowattheure, taxes et abonnement compris</p>}
            <table className="bill-lines">
              <thead>
                <tr><th scope="col">Ligne</th><th scope="col">Hors taxes</th><th scope="col">TVA</th></tr>
              </thead>
              <tbody>
                {bill.lines.map((line) => (
                  <tr key={line.title}>
                    <th scope="row">
                      {line.title}
                      {line.quantity !== null && <small>{number(line.quantity, Number.isInteger(line.quantity) ? 0 : 1)} kWh × {line.price} FCFA</small>}
                    </th>
                    <td>{number(line.net)}</td>
                    <td>{number(line.vat)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </>
        )}
      </div>
      <SourceLine sources={[['edm-simulateur']]} note="Tarifs basse tension relevés le 28 décembre 2026. La redevance d’éclairage change d’une ville à l’autre ; hors de Bamako, elle n’est connue ici que pour le compteur 2F 10A." table="tarifs" />
    </div>
  )
}
