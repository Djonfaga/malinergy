import { useId } from 'react'
import { number } from '../lib/format.js'
import { Axis, Plot, TooltipRows } from './Plot.jsx'
import { columnPath, decimalsOf, labelStep, last, linear, niceTicks } from './scale.js'

const GAP = 2

// Des colonnes, simples ou empilées. `series` : [{ key, name, color, pattern }].
export function ColumnChart({ data, series, label, xLabel, xTitle = xLabel, unit, decimals = 0, height = 300, total, minGap = 44 }) {
  const hatch = useId()
  const sums = data.map((row) => series.reduce((sum, s) => sum + (row[s.key] ?? 0), 0))
  const ticks = niceTicks(Math.min(0, ...sums), Math.max(0, ...sums), 4)
  const tickDecimals = decimalsOf(ticks)
  const formatTick = (tick) => number(tick, tickDecimals)
  const left = 14 + 7.2 * Math.max(...ticks.map((tick) => formatTick(tick).length))
  const count = data.length

  return (
    <Plot
      count={count}
      height={height}
      margin={{ left, right: 4, top: 12, bottom: 28 }}
      label={label}
      xAt={(index, area) => area.left + ((index + 0.5) * (area.right - area.left)) / count}
      tooltip={(index) => (
        <TooltipRows
          title={xTitle(data[index])}
          rows={[
            ...series
              .filter((s) => data[index][s.key] !== null && data[index][s.key] !== undefined)
              .map((s) => ({ ...s, value: `${number(data[index][s.key], decimals)}\u00a0${unit}` })),
            ...(total ? [{ name: total, value: `${number(sums[index], decimals)}\u00a0${unit}`, color: 'transparent' }] : []),
          ]}
        />
      )}
    >
      {({ area, x, active }) => {
        const y = linear([ticks[0], last(ticks)], [area.bottom, area.top])
        const band = (area.right - area.left) / count
        const width = Math.min(24, Math.max(3, band * 0.68))
        const every = labelStep(count, area.right - area.left, minGap)
        return (
          <>
            <defs>
              <pattern id={hatch} width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
                <rect className="hatch-ground" width="6" height="6" />
                <line className="hatch-line" x1="0" x2="0" y1="0" y2="6" />
              </pattern>
            </defs>
            <Axis area={area} ticks={ticks} y={y} format={formatTick} />
            {active !== null && <rect className="band" x={x(active) - band / 2} width={band} y={area.top} height={area.bottom - area.top} />}
            {data.map((row, index) => {
              let floor = 0
              const drawn = series.filter((s) => row[s.key])
              return (
                <g key={xLabel(row)} opacity={active === null || active === index ? 1 : 0.55}>
                  {drawn.map((s, level) => {
                    const from = y(floor)
                    floor += row[s.key]
                    const top = level === drawn.length - 1
                    const to = y(floor)
                    const start = level > 0 ? from - GAP : from
                    return (
                      <path
                        key={s.key}
                        d={columnPath(x(index) - width / 2, width, start, Math.abs(start - to) < 1 ? start - 1 : to, top ? 4 : 0)}
                        fill={s.pattern ? `url(#${hatch})` : s.color}
                      />
                    )
                  })}
                  {index % every === 0 && (
                    <text className="x-label" x={x(index)} y={area.bottom + 19} textAnchor="middle">{xLabel(row)}</text>
                  )}
                </g>
              )
            })}
          </>
        )
      }}
    </Plot>
  )
}
