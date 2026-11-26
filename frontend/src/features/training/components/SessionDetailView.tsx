'use client'

import { Pencil } from 'lucide-react'
import { useMemo, useState } from 'react'
import { Badge, Button, Card, PageHeader, useToast } from 'virgo'
import { UiExerciseCard } from '@/core/components/ui/UiExerciseCard'
import { UiQueryBoundary } from '@/core/components/ui/UiQueryBoundary'
import { DAY_FOCUS_LABELS, FEELING_LABELS, FEELING_TONES } from '@/core/types/labels'
import { toFieldErrors, type ApiFieldError } from '@/core/utils/toFieldErrors'
import { toUserMessage } from '@/core/utils/toUserMessage'
import { useSessionDetail, useUpdateWorkoutLog } from '../hooks/useTrainingRoutines'
import { buildValuesFromSession } from '../schemas/workoutLogSchema'
import type { WorkoutLogBody } from '../types/trainingTypes'
import { SetLogForm } from './SetLogForm'

const dateTimeFormatter = new Intl.DateTimeFormat('es', { dateStyle: 'full', timeStyle: 'short' })

export function SessionDetailView({ sessionId }: { sessionId: string }) {
  const toast = useToast()
  const query = useSessionDetail(sessionId)
  const updateLog = useUpdateWorkoutLog(sessionId)
  const [editing, setEditing] = useState(false)
  const [errorMessage, setErrorMessage] = useState<string | null>(null)
  const [fieldErrors, setFieldErrors] = useState<ApiFieldError[]>([])
  const session = query.data
  const initialValues = useMemo(() => (session ? buildValuesFromSession(session) : null), [session])

  const submit = (body: WorkoutLogBody) => {
    setErrorMessage(null)
    setFieldErrors([])
    updateLog.mutate(body, {
      onSuccess: () => {
        toast.success('Entrenamiento actualizado')
        setEditing(false)
      },
      onError: (error) => {
        setErrorMessage(toUserMessage(error))
        setFieldErrors(toFieldErrors(error))
      },
    })
  }

  return (
    <>
      <PageHeader
        title={session?.day_name ?? 'Entrenamiento'}
        subtitle={session ? dateTimeFormatter.format(new Date(session.started_at)) : undefined}
        backHref="/progreso"
        actions={
          session && !editing ? (
            <Button size="sm" variant="soft" onClick={() => setEditing(true)}>
              <Pencil aria-hidden="true" size={14} /> Editar
            </Button>
          ) : null
        }
      />
      <UiQueryBoundary isPending={query.isPending} error={query.error} onRetry={() => void query.refetch()}>
        {session && editing && initialValues ? (
          <>
            <SetLogForm
              focus={session.day_focus}
              initialValues={initialValues}
              submitLabel="Guardar cambios"
              submitting={updateLog.isPending}
              errorMessage={errorMessage}
              fieldErrors={fieldErrors}
              onSubmit={submit}
            />
            <Button variant="ghost" onClick={() => setEditing(false)}>
              Cancelar edición
            </Button>
          </>
        ) : null}
        {session && !editing ? (
          <>
            <div className="flex flex-wrap gap-2">
              <Badge tone="accent">{DAY_FOCUS_LABELS[session.day_focus]}</Badge>
              <Badge tone={session.status === 'finished' ? 'pos' : 'neutral'}>
                {session.status === 'finished' ? 'Terminada' : 'En curso'}
              </Badge>
            </div>
            {session.notes ? <p className="text-text-2">{session.notes}</p> : null}
            {session.exercises.map((sessionExercise) => (
              <Card key={sessionExercise.id} className="flex flex-col gap-3">
                <UiExerciseCard exercise={sessionExercise.exercise} />
                <ol className="flex flex-col gap-2">
                  {sessionExercise.sets.map((set) => (
                    <li
                      key={set.id}
                      className="flex flex-wrap items-center gap-2 rounded-control bg-surface-2 px-3 py-2 text-sm"
                    >
                      <span className="font-semibold">Serie {set.set_number}</span>
                      <span>
                        {set.reps} × {set.weight_kg} kg
                      </span>
                      <Badge tone={FEELING_TONES[set.feeling]}>{FEELING_LABELS[set.feeling]}</Badge>
                      {set.comment ? <span className="text-muted">«{set.comment}»</span> : null}
                    </li>
                  ))}
                </ol>
                <Button href={`/progreso/ejercicio/${sessionExercise.exercise.id}`} variant="ghost" size="sm">
                  Ver progreso del ejercicio
                </Button>
              </Card>
            ))}
          </>
        ) : null}
      </UiQueryBoundary>
    </>
  )
}
