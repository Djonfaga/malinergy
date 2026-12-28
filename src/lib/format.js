// Les nombres à la française, écrits de la même façon par le serveur et par le navigateur.

const NARROW = '\u202f'
const MINUS = '\u2212'

export function number(value, decimals = 0) {
  if (value === null || value === undefined) return '–'
  const [whole, rest] = Math.abs(value).toFixed(decimals).split('.')
  const text = whole.replace(/\B(?=(\d{3})+$)/g, NARROW) + (rest ? `,${rest}` : '')
  const isZero = !/[1-9]/.test(text)
  return (value < 0 && !isZero ? MINUS : '') + text
}

// Un écart garde toujours son signe : +16 %, −35 %.
export function signed(value, decimals = 0) {
  const text = number(value, decimals)
  return value > 0 && /[1-9]/.test(text) ? `+${text}` : text
}

export function percentChange(from, to) {
  return (100 * (to - from)) / from
}

const MONTHS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']

// « 2026-12-24 » devient « 24 décembre 2026 » ; « 2026-12 » et « 2026 » passent aussi.
export function longDate(iso) {
  const [year, month, day] = iso.split('-')
  if (!month) return year
  const name = MONTHS[Number(month) - 1]
  if (!day) return `${name} ${year}`
  return `${day === '01' ? '1er' : Number(day)} ${name} ${year}`
}

// Lit un nombre tapé à la française : « 1 250 », « 87,5 ». Rend NaN si ce n'en est pas un.
export function readNumber(text) {
  const clean = text.replace(/\s/g, '').replace(',', '.')
  return clean === '' ? NaN : Number(clean)
}
