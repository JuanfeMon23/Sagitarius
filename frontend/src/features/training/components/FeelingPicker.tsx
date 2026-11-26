'use client'

import { Chip } from 'virgo'
import type { Feeling } from '@/core/types/api'
import { FEELING_LABELS, FEELING_ORDER, FEELING_TONES } from '@/core/types/labels'

type FeelingPickerProps = {
  value: Feeling | null
  onChange: (feeling: Feeling) => void
  disabled?: boolean
}

export function FeelingPicker({ value, onChange, disabled }: FeelingPickerProps) {
  return (
    <div role="group" aria-label="Sensación de la serie" className="flex flex-wrap gap-2">
      {FEELING_ORDER.map((feeling) => (
        <Chip
          key={feeling}
          tone={FEELING_TONES[feeling]}
          selected={value === feeling}
          disabled={disabled}
          onClick={() => onChange(feeling)}
        >
          {FEELING_LABELS[feeling]}
        </Chip>
      ))}
    </div>
  )
}
