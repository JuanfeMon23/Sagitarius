'use client'

import { useState } from 'react'
import { Alert, Button, Modal } from 'virgo'
import { UiExerciseCard } from '@/core/components/ui/UiExerciseCard'
import type { DayFocus, ExerciseSummary } from '@/core/types/api'
import { toUserMessage } from '@/core/utils/toUserMessage'
import type { TargetsFormValues } from '../schemas/routinesSchemas'
import { ExercisePicker } from './ExercisePicker'
import { DEFAULT_TARGETS, RoutineTargetsForm } from './RoutineTargetsForm'

type AddDayExerciseModalProps = {
  open: boolean
  focus: DayFocus
  onClose: () => void
  onAdd: (exercise: ExerciseSummary, targets: TargetsFormValues) => Promise<unknown>
}

/** Paso 1: elegir ejercicio compatible. Paso 2: definir objetivos. Muestra el 422 de la API si llega. */
export function AddDayExerciseModal({ open, focus, onClose, onAdd }: AddDayExerciseModalProps) {
  const [selected, setSelected] = useState<ExerciseSummary | null>(null)
  const [errorMessage, setErrorMessage] = useState<string | null>(null)
  const [saving, setSaving] = useState(false)

  const close = () => {
    setSelected(null)
    setErrorMessage(null)
    onClose()
  }

  const submit = async (targets: TargetsFormValues) => {
    if (!selected) return
    setSaving(true)
    setErrorMessage(null)
    try {
      await onAdd(selected, targets)
      close()
    } catch (error) {
      setErrorMessage(toUserMessage(error))
    } finally {
      setSaving(false)
    }
  }

  return (
    <Modal
      open={open}
      onClose={close}
      title={selected ? 'Objetivos del ejercicio' : 'Agregar ejercicio'}
      size="lg"
      footer={
        selected ? (
          <>
            <Button variant="soft" onClick={() => setSelected(null)}>Cambiar ejercicio</Button>
            <Button type="submit" form="add-day-exercise-form" loading={saving}>Agregar</Button>
          </>
        ) : (
          <Button variant="soft" onClick={close}>Cancelar</Button>
        )
      }
    >
      {selected ? (
        <div className="flex flex-col gap-4">
          <UiExerciseCard exercise={selected} />
          {errorMessage ? <Alert tone="neg">{errorMessage}</Alert> : null}
          <RoutineTargetsForm formId="add-day-exercise-form" defaultValues={DEFAULT_TARGETS} onSubmit={(values) => void submit(values)} />
        </div>
      ) : (
        <ExercisePicker focus={focus} onSelect={setSelected} />
      )}
    </Modal>
  )
}

type EditTargetsModalProps = {
  open: boolean
  exerciseName: string
  initialTargets: TargetsFormValues
  onClose: () => void
  onSave: (targets: TargetsFormValues) => Promise<unknown>
}

export function EditTargetsModal({ open, exerciseName, initialTargets, onClose, onSave }: EditTargetsModalProps) {
  const [errorMessage, setErrorMessage] = useState<string | null>(null)
  const [saving, setSaving] = useState(false)

  const submit = async (targets: TargetsFormValues) => {
    setSaving(true)
    setErrorMessage(null)
    try {
      await onSave(targets)
      onClose()
    } catch (error) {
      setErrorMessage(toUserMessage(error))
    } finally {
      setSaving(false)
    }
  }

  return (
    <Modal
      open={open}
      onClose={onClose}
      title={exerciseName}
      footer={
        <>
          <Button variant="soft" onClick={onClose}>Cancelar</Button>
          <Button type="submit" form="edit-targets-form" loading={saving}>Guardar</Button>
        </>
      }
    >
      <div className="flex flex-col gap-4">
        {errorMessage ? <Alert tone="neg">{errorMessage}</Alert> : null}
        <RoutineTargetsForm formId="edit-targets-form" defaultValues={initialTargets} onSubmit={(values) => void submit(values)} />
      </div>
    </Modal>
  )
}
