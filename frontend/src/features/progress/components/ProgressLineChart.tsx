import { formatNumber } from '../utils/formatProgress'

export type ChartPoint = { label: string; value: number }

type ProgressLineChartProps = {
  /** Descripción accesible de lo que muestra la gráfica. */
  title: string
  unit: string
  points: readonly ChartPoint[]
}

const WIDTH = 320
const HEIGHT = 160
const PADDING = { top: 12, right: 12, bottom: 28, left: 40 }

/** Línea simple con puntos; color de serie desde el token accent de Virgo. */
export function ProgressLineChart({ title, unit, points }: ProgressLineChartProps) {
  const values = points.map((point) => point.value)
  const maxValue = Math.max(...values, 1)
  const minValue = Math.min(...values, 0)
  const span = maxValue - minValue || 1
  const plotWidth = WIDTH - PADDING.left - PADDING.right
  const plotHeight = HEIGHT - PADDING.top - PADDING.bottom

  const toX = (index: number) =>
    PADDING.left + (points.length === 1 ? plotWidth / 2 : (index / (points.length - 1)) * plotWidth)
  const toY = (value: number) => PADDING.top + plotHeight - ((value - minValue) / span) * plotHeight
  const polyline = points.map((point, index) => `${toX(index)},${toY(point.value)}`).join(' ')
  const lastPoint = points.at(-1)
  const summary = points.map((point) => `${point.label} ${formatNumber(point.value)} ${unit}`).join(', ')

  return (
    <figure className="flex flex-col gap-2">
      <figcaption className="flex items-baseline justify-between gap-2">
        <span className="font-semibold text-text">{title}</span>
        {lastPoint ? (
          <span className="text-sm text-muted">
            Último:{' '}
            <strong className="text-text">
              {formatNumber(lastPoint.value)} {unit}
            </strong>
          </span>
        ) : null}
      </figcaption>
      <svg viewBox={`0 0 ${WIDTH} ${HEIGHT}`} role="img" aria-label={`${title}: ${summary}`} className="w-full">
        {[minValue, minValue + span / 2, maxValue].map((tick) => (
          <g key={tick}>
            <line
              x1={PADDING.left}
              x2={WIDTH - PADDING.right}
              y1={toY(tick)}
              y2={toY(tick)}
              className="stroke-border"
              strokeWidth={1}
            />
            <text x={PADDING.left - 6} y={toY(tick) + 4} textAnchor="end" className="fill-muted text-[10px]">
              {formatNumber(Math.round(tick * 10) / 10)}
            </text>
          </g>
        ))}
        {points.length > 1 ? (
          <polyline
            points={polyline}
            fill="none"
            className="stroke-accent"
            strokeWidth={2.5}
            strokeLinejoin="round"
            strokeLinecap="round"
          />
        ) : null}
        {points.map((point, index) => (
          <circle
            key={`${point.label}-${index}`}
            cx={toX(index)}
            cy={toY(point.value)}
            r={4}
            className="fill-accent stroke-surface"
            strokeWidth={2}
          >
            <title>{`${point.label}: ${formatNumber(point.value)} ${unit}`}</title>
          </circle>
        ))}
        {points.map((point, index) =>
          index === 0 || index === points.length - 1 ? (
            <text
              key={`label-${index}`}
              x={toX(index)}
              y={HEIGHT - 8}
              textAnchor={points.length === 1 ? 'middle' : index === 0 ? 'start' : 'end'}
              className="fill-muted text-[10px]"
            >
              {point.label}
            </text>
          ) : null,
        )}
      </svg>
    </figure>
  )
}
