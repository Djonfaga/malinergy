import { useState } from 'react'
import { useWidth } from './useWidth.js'

// Le cadre d'un graphique : largeur, lecture à la souris, au doigt et aux flèches du clavier.
export function Plot({ count, height, margin, label, xAt, tooltip, children }) {
  const [ref, width] = useWidth()
  const [active, setActive] = useState(null)
  const area = { left: margin.left, right: width - margin.right, top: margin.top, bottom: height - margin.bottom }
  const x = (index) => xAt(index, area)

  function nearest(event) {
    const box = ref.current.getBoundingClientRect()
    const pointer = ((event.clientX - box.left) * width) / box.width
    let best = 0
    for (let i = 1; i < count; i += 1) if (Math.abs(x(i) - pointer) < Math.abs(x(best) - pointer)) best = i
    setActive(best)
  }

  function onKeyDown(event) {
    const moves = { ArrowRight: (i) => i + 1, ArrowLeft: (i) => i - 1, Home: () => 0, End: () => count - 1 }
    if (event.key === 'Escape') setActive(null)
    if (!moves[event.key]) return
    event.preventDefault()
    const from = active ?? (event.key === 'ArrowLeft' ? count : -1)
    setActive(Math.min(count - 1, Math.max(0, moves[event.key](from))))
  }

  return (
    <div
      ref={ref}
      className="plot"
      style={{ height }}
      tabIndex={0}
      role="group"
      aria-label={`${label} Les flèches gauche et droite lisent les valeurs.`}
      onPointerMove={nearest}
      onPointerDown={nearest}
      onPointerLeave={(event) => event.pointerType === 'mouse' && setActive(null)}
      onKeyDown={onKeyDown}
      onBlur={() => setActive(null)}
    >
      <svg viewBox={`0 0 ${width} ${height}`} aria-hidden="true" focusable="false">
        {children({ area, width, x, active })}
      </svg>
      <div aria-live="polite">
        {active !== null && (
          <div className="tooltip" style={{ left: `${(100 * x(active)) / width}%` }} data-side={x(active) > width / 2 ? 'left' : 'right'}>
            {tooltip(active)}
          </div>
        )}
      </div>
    </div>
  )
}

export function TooltipRows({ title, rows }) {
  return (
    <>
      <p className="tooltip-title">{title}</p>
      <ul>
        {rows.map(({ name, value, color, pattern, shape }) => (
          <li key={name}>
            <span className="key" data-pattern={pattern} data-shape={shape} style={{ '--key': color }} />
            <strong>{value}</strong> <span>{name}</span>
          </li>
        ))}
      </ul>
    </>
  )
}

export function Axis({ area, ticks, y, format }) {
  return (
    <g className="axis">
      {ticks.map((tick) => (
        <g key={tick}>
          <line x1={area.left} x2={area.right} y1={y(tick)} y2={y(tick)} data-zero={tick === 0} />
          <text x={area.left - 8} y={y(tick)} dy="0.32em" textAnchor="end">{format(tick)}</text>
        </g>
      ))}
    </g>
  )
}
