import { number } from '../lib/format.js'
import { Axis, Plot, TooltipRows } from './Plot.jsx'
import { decimalsOf, labelStep, last, linear, niceTicks } from './scale.js'

function path(points) {
  let pen = 'M'
  return points
    .map((point) => {
      if (!point) {
        pen = 'M'
        return ''
      }
      const step = `${pen}${point[0].toFixed(1)},${point[1].toFixed(1)}`
      pen = 'L'
      return step
    })
    .join('')
}

// Des courbes. `series` : [{ key, name, color }]. `reference` : { value, name }.
export function LineChart({
  data, series, label, xLabel, xTitle = xLabel, unit, decimals = 0, height = 300, minGap = 48,
  domain, reference, endLabels = false, every: fixedStep,
}) {
  const values = series.flatMap((s) => data.map((row) => row[s.key])).filter((v) => v !== null && v !== undefined)
  const [low, high] = domain ?? [Math.min(0, ...values), Math.max(...values)]
  const ticks = niceTicks(low, high, 4)
  const tickDecimals = decimalsOf(ticks)
  const formatTick = (tick) => number(tick, tickDecimals)
  const left = 14 + 7.2 * Math.max(...ticks.map((tick) => formatTick(tick).length))
  const right = endLabels ? 16 + 7.4 * Math.max(...series.map((s) => s.name.length)) : 14
  const count = data.length

  return (
    <Plot
      count={count}
      height={height}
      margin={{ left, right, top: 14, bottom: 28 }}
      label={label}
      xAt={(index, area) => area.left + (index * (area.right - area.left)) / (count - 1)}
      tooltip={(index) => (
        <TooltipRows
          title={xTitle(data[index])}
          rows={series
            .filter((s) => data[index][s.key] !== null && data[index][s.key] !== undefined)
            .map((s) => ({ ...s, shape: 'line', value: `${number(data[index][s.key], decimals)}\u00a0${unit}` }))}
        />
      )}
    >
      {({ area, x, active }) => {
        const y = linear([ticks[0], last(ticks)], [area.bottom, area.top])
        const every = fixedStep?.(area.right - area.left) ?? labelStep(count, area.right - area.left, minGap)
        return (
          <>
            <Axis area={area} ticks={ticks} y={y} format={formatTick} />
            {data.map((row, index) => index % every === 0 && (
              <text key={xLabel(row)} className="x-label" x={x(index)} y={area.bottom + 19} textAnchor="middle">{xLabel(row)}</text>
            ))}
            {reference && (
              <g className="reference">
                <line x1={area.left} x2={area.right} y1={y(reference.value)} y2={y(reference.value)} />
                <text x={area.right} y={y(reference.value) + 16} textAnchor="end">{reference.name}</text>
              </g>
            )}
            {active !== null && <line className="crosshair" x1={x(active)} x2={x(active)} y1={area.top} y2={area.bottom} />}
            {series.map((s) => {
              const points = data.map((row, index) => (row[s.key] === null || row[s.key] === undefined ? null : [x(index), y(row[s.key])]))
              const end = last(points)
              return (
                <g key={s.key}>
                  <path className="line" d={path(points)} stroke={s.color} />
                  {end && <circle className="marker" cx={end[0]} cy={end[1]} r="4.5" fill={s.color} />}
                  {end && endLabels && <text className="end-label" x={end[0] + 10} y={end[1]} dy="0.32em">{s.name}</text>}
                  {active !== null && points[active] && <circle className="marker" cx={points[active][0]} cy={points[active][1]} r="4.5" fill={s.color} />}
                </g>
              )
            })}
          </>
        )
      }}
    </Plot>
  )
}
