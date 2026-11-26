'use client'

import { useState } from 'react'
import { Alert, Badge, Card, EmptyState, PageHeader } from 'virgo'
import { UiQueryBoundary } from '@/core/components/ui/UiQueryBoundary'
import { DAY_FOCUS_LABELS } from '@/core/types/labels'
import { useTrainingRoutineDays, useTrainingRoutines } from '../hooks/useTrainingRoutines'

export function WorkoutDayChooser() {
  const [routineId, setRoutineId] = useState<string | null>(null)
  const [dayId, setDayId] = useState<string | null>(null)
  const routines = useTrainingRoutines()
  const routineDetail = useTrainingRoutineDays(routineId)
  const chosenDay = routineDetail.data?.days.find((day) => day.id === dayId)

  return (
    <>
      <PageHeader
        title="Registrar entrenamiento"
        subtitle={routineId ? 'Elige el día' : 'Elige la rutina'}
        backHref={routineId ? undefined : '/'}
      />
      {routineId ? (
        <button type="button" onClick={() => { setRoutineId(null); setDayId(null) }} className="self-start text-sm text-muted underline">
          Cambiar rutina
        </button>
      ) : null}
      {!routineId ? (
        <UiQueryBoundary isPending={routines.isPending} error={routines.error} onRetry={() => void routines.refetch()}>
          {routines.data && routines.data.length === 0 ? (
            <EmptyState title="No tienes rutinas" description="Crea una rutina con al menos un día para registrar entrenamientos." />
          ) : (
            <ul className="flex flex-col gap-3">
              {routines.data?.map((routine) => (
                <li key={routine.id}>
                  <button type="button" onClick={() => setRoutineId(routine.id)} className="w-full text-left focus-visible:outline-2 focus-visible:outline-accent">
                    <Card className="transition hover:bg-surface-2">
                      <p className="font-semibold">{routine.name}</p>
                      {routine.description ? <p className="text-sm text-muted">{routine.description}</p> : null}
                    </Card>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </UiQueryBoundary>
      ) : (
        <UiQueryBoundary isPending={routineDetail.isPending} error={routineDetail.error} onRetry={() => void routineDetail.refetch()}>
          {routineDetail.data && routineDetail.data.days.length === 0 ? (
            <EmptyState title="Esta rutina no tiene días" description="Agrégale un día desde Rutinas." />
          ) : (
            <ul className="flex flex-col gap-3">
              {routineDetail.data?.days.map((day) => (
                <li key={day.id}>
                  <button type="button" aria-pressed={day.id === dayId} onClick={() => setDayId(day.id)} className="w-full text-left focus-visible:outline-2 focus-visible:outline-accent">
                    <Card className={day.id === dayId ? 'border-accent' : 'transition hover:bg-surface-2'}>
                      <p className="font-semibold">{day.name}</p>
                      <div className="mt-1 flex gap-2">
                        <Badge tone="accent">{DAY_FOCUS_LABELS[day.focus]}</Badge>
                        <Badge>{day.exercises.length} ejercicios</Badge>
                      </div>
                    </Card>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </UiQueryBoundary>
      )}
      {chosenDay ? (
        <Alert tone="info" title={`Elegiste «${chosenDay.name}»`}>
          El registro de series con sensaciones llega en la siguiente entrega.
        </Alert>
      ) : null}
    </>
  )
}
