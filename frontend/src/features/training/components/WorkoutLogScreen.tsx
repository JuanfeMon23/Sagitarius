'use client'

import { useRouter } from 'next/navigation'
import { useMemo, useState } from 'react'
import { useToast } from 'virgo'
import { UiQueryBoundary } from '@/core/components/ui/UiQueryBoundary'
import { toFieldErrors, type ApiFieldError } from '@/core/utils/toFieldErrors'
import { toUserMessage } from '@/core/utils/toUserMessage'
import { useCreateWorkoutLog, useDayTemplate } from '../hooks/useTrainingRoutines'
import { buildValuesFromTemplate } from '../schemas/workoutLogSchema'
import type { WorkoutLogBody } from '../types/trainingTypes'
import { SetLogForm } from './SetLogForm'

type WorkoutLogScreenProps = {
  routineId: string
  dayId: string
}

/** Registro de un entrenamiento ya hecho: formulario precargado con la plantilla del día. */
export function WorkoutLogScreen({ routineId, dayId }: WorkoutLogScreenProps) {
  const router = useRouter()
  const toast = useToast()
  const template = useDayTemplate(routineId, dayId)
  const createLog = useCreateWorkoutLog()
  const [errorMessage, setErrorMessage] = useState<string | null>(null)
  const [fieldErrors, setFieldErrors] = useState<ApiFieldError[]>([])
  const initialValues = useMemo(
    () => (template.data ? buildValuesFromTemplate(template.data, new Date()) : null),
    [template.data],
  )

  const submit = (body: WorkoutLogBody) => {
    setErrorMessage(null)
    setFieldErrors([])
    createLog.mutate(
      { ...body, routine_day_id: dayId },
      {
        onSuccess: (session) => {
          toast.success('Entrenamiento guardado')
          router.push(`/progreso/sesion/${session.id}`)
        },
        onError: (error) => {
          setErrorMessage(toUserMessage(error))
          setFieldErrors(toFieldErrors(error))
        },
      },
    )
  }

  return (
    <UiQueryBoundary isPending={template.isPending} error={template.error} onRetry={() => void template.refetch()}>
      {template.data && initialValues ? (
        <SetLogForm
          focus={template.data.day_focus}
          initialValues={initialValues}
          submitLabel="Guardar entrenamiento"
          submitting={createLog.isPending}
          errorMessage={errorMessage}
          fieldErrors={fieldErrors}
          onSubmit={submit}
        />
      ) : null}
    </UiQueryBoundary>
  )
}
