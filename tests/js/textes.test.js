import assert from 'node:assert/strict'
import { readdir, readFile } from 'node:fs/promises'
import { test } from 'node:test'
import { columnPath, labelStep, linear, niceTicks } from '../../src/charts/scale.js'
import { longDate, number, percentChange, readNumber, signed } from '../../src/lib/format.js'

test('les nombres s’écrivent à la française', () => {
  assert.equal(number(1842.72), '1\u202f843')
  assert.equal(number(1234567.891, 2), '1\u202f234\u202f567,89')
  assert.equal(number(-62.2, 1), '\u221262,2')
  assert.equal(number(-0.04, 1), '0,0')
  assert.equal(number(null), '–')
  assert.equal(signed(16.3), '+16')
  assert.equal(signed(0.2), '0')
  assert.equal(Math.round(percentChange(2837.9, 1842.7)), -35)
})

test('un nombre tapé se lit avec espace et virgule', () => {
  assert.equal(readNumber('1 250'), 1250)
  assert.equal(readNumber('1\u202f250,5'), 1250.5)
  assert.equal(readNumber(' 0 '), 0)
  for (const text of ['', '  ', 'abc', '1,2,3']) assert.ok(Number.isNaN(readNumber(text)), text)
})

test('les dates se lisent, complètes ou non', () => {
  assert.equal(longDate('2026-12-24'), '24 décembre 2026')
  assert.equal(longDate('2024-06-01'), '1er juin 2024')
  assert.equal(longDate('2026-01'), 'janvier 2026')
  assert.equal(longDate('2021'), '2021')
})

test('les graduations sont rondes et couvrent les données', () => {
  assert.deepEqual(niceTicks(0, 2887.3, 4), [0, 1000, 2000, 3000])
  const ticks = niceTicks(-209.6, 17.5, 4)
  assert.ok(ticks[0] <= -209.6 && ticks[ticks.length - 1] >= 17.5 && ticks.includes(0))
  assert.equal(linear([0, 10], [100, 0])(5), 50)
  assert.equal(labelStep(21, 300, 44), 4)
})

test('une colonne négative descend sous la ligne', () => {
  assert.ok(columnPath(0, 10, 100, 60).startsWith('M0,100V64'))
  assert.ok(columnPath(0, 10, 100, 140).startsWith('M0,100V136'))
})

// Le nom d'un article sert d'adresse : il ne change pas sans qu'on le voie.
test('chaque article existe', async () => {
  const index = await readFile(new URL('../../src/analyses/index.js', import.meta.url), 'utf8')
  const files = await readdir(new URL('../../src/analyses/', import.meta.url))
  const named = [...index.matchAll(/import\('\.\/(\w+\.jsx)'\)/g)].map((match) => match[1])
  assert.equal(named.length, 6)
  for (const file of named) assert.ok(files.includes(file), file)
  assert.deepEqual([...index.matchAll(/slug: '([^']+)'/g)].map((match) => match[1]), ['carburant', 'prix-et-cout', 'facture', 'centrales-solaires', 'villes-isolees', 'ligne-manantali'])
})
