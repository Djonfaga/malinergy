import { useId, useState } from 'react'
import history from '@data/historique.json'
import { Bars } from '../charts/Bars.jsx'
import { last } from '../charts/scale.js'
import computed from '../data/calculs.json'
import { number } from '../lib/format.js'
import { solarCost } from '../lib/solar.js'
import { SourceLine } from './text.jsx'

const { hypotheses, carburant_fcfa: fuel } = computed.solaire

const FIELDS = [
  { key: 'cout_wc', label: 'Prix du chantier', unit: 'FCFA par watt-crête', min: 300, max: 1500, step: 10, decimals: 0, note: 'Contrat de Safo, batteries comprises : 658' },
  { key: 'productible', label: 'Production', unit: 'kWh par kWc et par an', min: 1200, max: 2000, step: 10, decimals: 0, note: 'Mesurée à Kita en 2024 : 1 650' },
  { key: 'taux_pct', label: 'Taux d’intérêt', unit: '% par an', min: 0, max: 15, step: 0.5, decimals: 1, note: 'Hypothèse' },
  { key: 'duree_ans', label: 'Durée de vie', unit: 'ans', min: 10, max: 35, step: 1, decimals: 0, note: 'Hypothèse' },
  { key: 'entretien_pct', label: 'Entretien', unit: '% du chantier par an', min: 0, max: 5, step: 0.1, decimals: 1, note: 'Hypothèse' },
  { key: 'vieillissement_pct', label: 'Usure des panneaux', unit: '% par an', min: 0, max: 2, step: 0.1, decimals: 1, note: 'Hypothèse' },
]

export function SolarCalculator() {
  const id = useId()
  const [values, setValues] = useState(hypotheses)
  const cost = solarCost(values)
  const latest = last(history.lignes)
  const changed = FIELDS.some(({ key }) => values[key] !== hypotheses[key])

  return (
    <div className="calculator">
      <form className="calculator-form" onSubmit={(event) => event.preventDefault()}>
        {FIELDS.map(({ key, label, unit, min, max, step, decimals, note }) => (
          <div className="slider" key={key}>
            <label htmlFor={`${id}-${key}`}>{label}</label>
            <output htmlFor={`${id}-${key}`}><strong>{number(values[key], decimals)}</strong> {unit}</output>
            <input id={`${id}-${key}`} type="range" min={min} max={max} step={step} value={values[key]} onChange={(event) => setValues({ ...values, [key]: Number(event.target.value) })} />
            <p className="hint">{note}</p>
          </div>
        ))}
        <button type="button" className="button-quiet" disabled={!changed} onClick={() => setValues(hypotheses)}>Revenir aux valeurs de départ</button>
      </form>

      <div className="calculator-result" aria-live="polite">
        <p className="result-label">Coût d’un kilowattheure solaire</p>
        <p className="result-value">{number(cost)} <span>FCFA</span></p>
        <Bars
          decimals={0}
          max={Math.max(latest.cout_revient_fcfa, cost)}
          rows={[
            { label: 'Solaire, vos réglages', value: cost, color: 'var(--solar)' },
            { label: 'Prix de vente moyen, 2024', value: latest.prix_moyen_fcfa, color: 'var(--previous)' },
            { label: 'Carburant d’un kWh thermique, 2024', value: fuel, color: 'var(--thermal)' },
            { label: 'Coût moyen d’EDM-SA, 2024', value: latest.cout_revient_fcfa, color: 'var(--previous)' },
          ]}
        />
        <p className="result-note">Le calcul porte sur l’énergie du jour. À la pointe de 22 h, une centrale sans batterie ne donne rien.</p>
      </div>
      <SourceLine sources={[['safo-2026'], ['edm-2024', '72, 93']]} note="Calcul de Malinergy, sans impôts ni raccordement." />
    </div>
  )
}
