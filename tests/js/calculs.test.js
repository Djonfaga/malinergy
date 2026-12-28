import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { test } from 'node:test'
import { citiesFor, computeBill } from '../../src/lib/bill.js'
import { solarCost } from '../../src/lib/solar.js'

const read = async (path) => JSON.parse(await readFile(new URL(`../../${path}`, import.meta.url), 'utf8'))
const tariffs = await read('malinergy/data/tarifs.json')
const computed = await read('src/data/calculs.json')

test('les factures sont celles du simulateur d’EDM-SA', () => {
  for (const { compteur, ville, kwh, ht, taxes, ttc } of tariffs.cas_verifies) {
    const bill = computeBill(tariffs, compteur, kwh, ville)
    assert.equal(bill.total, ttc, `${compteur}, ${kwh} kWh, ${ville}`)
    if (ht !== null) assert.deepEqual([bill.net, bill.vat], [ht, taxes], `${compteur}, ${kwh} kWh`)
  }
})

test('le site et le programme Python donnent la même facture', () => {
  for (const { compteur, kwh, total } of computed.factures) assert.equal(computeBill(tariffs, compteur, kwh).total, total)
})

test('sans consommation, il reste la location et l’éclairage', () => {
  const bill = computeBill(tariffs, '2F 10A', 0)
  assert.deepEqual(bill.lines.map((line) => line.title), ['Location du compteur', 'Éclairage public'])
  assert.equal(bill.perKwh, null)
})

test('une demande impossible est refusée', () => {
  assert.throws(() => computeBill(tariffs, '3F 7A', 10), RangeError)
  for (const kwh of [-1, NaN, Infinity, 1e7]) assert.throws(() => computeBill(tariffs, '2F 5A', kwh), RangeError)
  assert.throws(() => computeBill(tariffs, '2F 5A', 10, 'Gao'), RangeError)
})

test('les villes proposées ont toutes une redevance connue', () => {
  for (const { compteur } of tariffs.lignes) for (const city of citiesFor(tariffs, compteur)) assert.ok(computeBill(tariffs, compteur, 100, city).total > 0)
})

test('le coût solaire est celui du programme Python', () => {
  assert.ok(Math.abs(solarCost(computed.solaire.hypotheses) - computed.solaire.cout_fcfa) < 0.01)
})

test('à taux nul et sans usure, le coût est une simple division', () => {
  const cost = solarCost({ cout_wc: 500, productible: 2000, entretien_pct: 0, taux_pct: 0, duree_ans: 25, vieillissement_pct: 0 })
  assert.ok(Math.abs(cost - 500_000 / (2000 * 25)) < 1e-9)
})
