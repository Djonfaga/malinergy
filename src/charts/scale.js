export const last = (list) => list[list.length - 1]

// Des graduations rondes : 0, 500, 1 000… plutôt que 0, 471, 942.
export function niceTicks(min, max, count = 5) {
  const span = max - min || 1
  const raw = span / count
  const power = 10 ** Math.floor(Math.log10(raw))
  const step = [1, 2, 2.5, 5, 10].find((factor) => factor * power >= raw) * power
  const first = Math.floor(min / step)
  const last = Math.ceil(max / step)
  return Array.from({ length: last - first + 1 }, (_, i) => Number(((first + i) * step).toPrecision(12)))
}

export function linear([d0, d1], [r0, r1]) {
  return (value) => r0 + ((value - d0) / (d1 - d0)) * (r1 - r0)
}

export function decimalsOf(ticks) {
  return Math.max(...ticks.map((tick) => (String(tick).split('.')[1] ?? '').length))
}

const STEPS = [1, 2, 3, 4, 5, 10, 20, 50, 100]

// Une étiquette sur deux, cinq ou dix, selon la place.
export function labelStep(count, width, minGap) {
  return STEPS.find((step) => (width / count) * step >= minGap) ?? last(STEPS)
}

// Une colonne : arrondie du côté de la valeur, droite sur la ligne de base.
export function columnPath(x, width, base, end, radius = 4) {
  const direction = end < base ? -1 : 1
  const r = Math.min(radius, width / 2, Math.abs(end - base))
  return `M${x},${base}V${end - direction * r}Q${x},${end} ${x + r},${end}H${x + width - r}Q${x + width},${end} ${x + width},${end - direction * r}V${base}Z`
}
