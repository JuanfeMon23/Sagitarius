import Image from 'next/image'
import { Badge, cn } from 'virgo'
import type { ReactNode } from 'react'
import type { ExerciseSummary } from '../../types/api'
import { REGION_LABELS, formatEquipment } from '../../types/labels'

type UiExerciseCardProps = {
  exercise: ExerciseSummary
  /** Contenido a la derecha (acciones, objetivos). */
  trailing?: ReactNode
  className?: string
}

export function UiExerciseCard({ exercise, trailing, className }: UiExerciseCardProps) {
  const imageUrl = exercise.images[0]
  return (
    <div className={cn('flex items-center gap-3', className)}>
      {imageUrl ? (
        <Image
          src={imageUrl}
          alt={exercise.name_es}
          width={64}
          height={64}
          unoptimized
          className="size-16 shrink-0 rounded-control bg-surface-2 object-cover"
        />
      ) : (
        <div aria-hidden="true" className="size-16 shrink-0 rounded-control bg-surface-2" />
      )}
      <div className="min-w-0 flex-1">
        <p className="truncate font-semibold text-text">{exercise.name_es}</p>
        <div className="mt-1 flex flex-wrap gap-1.5">
          <Badge tone="accent">{REGION_LABELS[exercise.region]}</Badge>
          <Badge>{formatEquipment(exercise.equipment)}</Badge>
        </div>
      </div>
      {trailing}
    </div>
  )
}
