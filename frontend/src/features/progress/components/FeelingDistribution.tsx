import { Badge } from 'virgo'
import type { Feeling } from '@/core/types/api'
import { FEELING_LABELS, FEELING_ORDER, FEELING_TONES } from '@/core/types/labels'

const SEGMENT_CLASSES: Record<Feeling, string> = {
  muy_debil: 'bg-info',
  debil: 'bg-pos',
  normal: 'bg-muted',
  pesado: 'bg-accent',
  muy_pesado: 'bg-neg',
}

type FeelingDistributionProps = {
  counts: Partial<Record<Feeling, number>>
}

/** Barra apilada del frío al cálido; cada tramo se rotula con nombre y cantidad (no depende solo del color). */
export function FeelingDistribution({ counts }: FeelingDistributionProps) {
  const total = FEELING_ORDER.reduce((sum, feeling) => sum + (counts[feeling] ?? 0), 0)
  const summary = FEELING_ORDER.map((feeling) => `${FEELING_LABELS[feeling]} ${counts[feeling] ?? 0}`).join(', ')
  return (
    <figure className="flex flex-col gap-3">
      <figcaption className="font-semibold text-text">Distribución de sensaciones</figcaption>
      {total === 0 ? (
        <p className="text-sm text-muted">Aún no hay series registradas.</p>
      ) : (
        <>
          <div role="img" aria-label={`Sensaciones: ${summary}`} className="flex h-4 overflow-hidden rounded-full bg-surface-3">
            {FEELING_ORDER.map((feeling) => {
              const count = counts[feeling] ?? 0
              return count > 0 ? (
                <div key={feeling} className={SEGMENT_CLASSES[feeling]} style={{ width: `${(count / total) * 100}%` }} />
              ) : null
            })}
          </div>
          <ul className="flex flex-wrap gap-2">
            {FEELING_ORDER.map((feeling) => (
              <li key={feeling}>
                <Badge tone={FEELING_TONES[feeling]}>
                  {FEELING_LABELS[feeling]}: {counts[feeling] ?? 0}
                </Badge>
              </li>
            ))}
          </ul>
        </>
      )}
    </figure>
  )
}
