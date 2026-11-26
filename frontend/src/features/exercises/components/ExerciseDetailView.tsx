'use client'

import Image from 'next/image'
import { Badge, Button, Card, PageHeader } from 'virgo'
import { UiQueryBoundary } from '@/core/components/ui/UiQueryBoundary'
import { REGION_LABELS, formatEquipment } from '@/core/types/labels'
import { useExercise } from '../hooks/useExercises'

export function ExerciseDetailView({ exerciseId }: { exerciseId: string }) {
  const query = useExercise(exerciseId)
  const exercise = query.data
  return (
    <>
      <PageHeader
        title={exercise?.name_es ?? 'Ejercicio'}
        subtitle={exercise?.name_en}
        backHref="/ejercicios"
        actions={
          exercise ? (
            <Button href={`/progreso/ejercicio/${exercise.id}`} variant="soft" size="sm">
              Ver progreso
            </Button>
          ) : null
        }
      />
      <UiQueryBoundary isPending={query.isPending} error={query.error} onRetry={() => void query.refetch()}>
        {exercise ? (
          <>
            <div className="flex flex-wrap gap-2">
              <Badge tone="accent">{REGION_LABELS[exercise.region]}</Badge>
              <Badge>{formatEquipment(exercise.equipment)}</Badge>
              {exercise.level ? <Badge>{exercise.level}</Badge> : null}
            </div>
            {exercise.images.length > 0 ? (
              <div className="grid grid-cols-2 gap-3">
                {exercise.images.map((imageUrl, index) => (
                  <Image
                    key={imageUrl}
                    src={imageUrl}
                    alt={`${exercise.name_es}, posición ${index + 1}`}
                    width={480}
                    height={360}
                    unoptimized
                    className="w-full rounded-card bg-surface-2 object-cover"
                  />
                ))}
              </div>
            ) : null}
            <Card>
              <h2 className="mb-2 font-semibold">Músculos</h2>
              <p className="text-sm text-text-2">Principales: {exercise.primary_muscles.join(', ') || '—'}</p>
              <p className="text-sm text-text-2">Secundarios: {exercise.secondary_muscles.join(', ') || '—'}</p>
            </Card>
            <Card>
              <h2 className="mb-2 font-semibold">Instrucciones</h2>
              {exercise.instructions.length > 0 ? (
                <ol className="list-decimal space-y-2 pl-5 text-sm text-text-2">
                  {exercise.instructions.map((step) => (
                    <li key={step}>{step}</li>
                  ))}
                </ol>
              ) : (
                <p className="text-sm text-muted">Sin instrucciones registradas.</p>
              )}
            </Card>
          </>
        ) : null}
      </UiQueryBoundary>
    </>
  )
}
