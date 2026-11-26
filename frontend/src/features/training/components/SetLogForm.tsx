'use client'

import { zodResolver } from '@hookform/resolvers/zod'
import { Plus, Trash2 } from 'lucide-react'
import { useEffect, useState } from 'react'
import { Controller, useFieldArray, useForm, useFormState, type Control, type FieldPath, type UseFormGetValues } from 'react-hook-form'
import { Alert, Badge, Button, Card, FormField, Modal, NumberStepper, Textarea, TextInput } from 'virgo'
import { UiExerciseCard } from '@/core/components/ui/UiExerciseCard'
import { UiExercisePicker } from '@/core/components/ui/UiExercisePicker'
import type { DayFocus } from '@/core/types/api'
import { FEELING_LABELS } from '@/core/types/labels'
import {
  buildExerciseFromPicker,
  buildLogBody,
  workoutFormSchema,
  type ExerciseFormValues,
  type WorkoutFormOutput,
  type WorkoutFormValues,
} from '../schemas/workoutLogSchema'
import type { ApiFieldError } from '@/core/utils/toFieldErrors'
import type { WorkoutLogBody } from '../types/trainingTypes'
import { FeelingPicker } from './FeelingPicker'

type SetLogFormProps = {
  /** Enfoque del día: filtra los ejercicios que se pueden agregar. */
  focus: DayFocus
  initialValues: WorkoutFormValues
  submitLabel: string
  submitting: boolean
  /** Mensaje de la API (nunca la respuesta cruda). */
  errorMessage?: string | null
  /** `details` de la API: se asignan a los campos cuyo nombre coincide. */
  fieldErrors?: ApiFieldError[]
  onSubmit: (body: WorkoutLogBody) => void
}

export function SetLogForm({ focus, initialValues, submitLabel, submitting, errorMessage, fieldErrors, onSubmit }: SetLogFormProps) {
  const { control, register, handleSubmit, setError, getValues, formState } = useForm<WorkoutFormValues, unknown, WorkoutFormOutput>({
    resolver: zodResolver(workoutFormSchema),
    defaultValues: initialValues,
  })
  const exercises = useFieldArray({ control, name: 'exercises' })
  const [pickerOpen, setPickerOpen] = useState(false)

  useEffect(() => {
    for (const fieldError of fieldErrors ?? []) {
      setError(fieldError.field as FieldPath<WorkoutFormValues>, { message: fieldError.message })
    }
  }, [fieldErrors, setError])

  const exercisesError = formState.errors.exercises?.root?.message ?? formState.errors.exercises?.message

  return (
    <form onSubmit={handleSubmit((values) => onSubmit(buildLogBody(values)))} noValidate className="flex flex-col gap-4">
      {errorMessage ? <Alert tone="neg">{errorMessage}</Alert> : null}

      <Card>
        <FormField label="Fecha y hora" error={formState.errors.started_at?.message} hint="Puedes registrar un entrenamiento pasado.">
          {(controlProps) => <TextInput {...controlProps} type="datetime-local" {...register('started_at')} />}
        </FormField>
      </Card>

      {exercises.fields.map((field, exerciseIndex) => (
        <ExerciseLogSection
          key={field.id}
          control={control}
          getValues={getValues}
          exercise={field}
          exerciseIndex={exerciseIndex}
          onRemove={() => exercises.remove(exerciseIndex)}
        />
      ))}
      {exercisesError ? <Alert tone="neg">{exercisesError}</Alert> : null}

      <Button variant="dashed" onClick={() => setPickerOpen(true)}>
        <Plus aria-hidden="true" size={16} /> Agregar ejercicio
      </Button>

      <Card>
        <FormField label="Notas de la sesión" error={formState.errors.notes?.message}>
          {(controlProps) => <Textarea {...controlProps} rows={3} {...register('notes')} />}
        </FormField>
      </Card>

      <Button type="submit" size="lg" full loading={submitting}>
        {submitLabel}
      </Button>

      <Modal open={pickerOpen} onClose={() => setPickerOpen(false)} title="Agregar ejercicio" size="lg">
        <UiExercisePicker
          focus={focus}
          onSelect={(exercise) => {
            exercises.append(buildExerciseFromPicker(exercise))
            setPickerOpen(false)
          }}
        />
      </Modal>
    </form>
  )
}

type ExerciseLogSectionProps = {
  control: Control<WorkoutFormValues, unknown, WorkoutFormOutput>
  getValues: UseFormGetValues<WorkoutFormValues>
  exercise: ExerciseFormValues
  exerciseIndex: number
  onRemove: () => void
}

function ExerciseLogSection({ control, getValues, exercise, exerciseIndex, onRemove }: ExerciseLogSectionProps) {
  const base = `exercises.${exerciseIndex}` as const
  const sets = useFieldArray({ control, name: `${base}.sets` })
  const { last } = exercise

  return (
    <section aria-label={exercise.exercise.name_es} className="flex flex-col gap-3 rounded-card border border-border bg-surface p-4 shadow-card">
      <UiExerciseCard
        exercise={exercise.exercise}
        trailing={
          <Button variant="icon" aria-label={`Quitar ejercicio ${exercise.exercise.name_es}`} onClick={onRemove}>
            <Trash2 size={18} />
          </Button>
        }
      />

      {last ? (
        <div className="rounded-control bg-surface-2 p-3 text-sm text-text-2">
          <p className="font-semibold text-text">
            Última vez · {new Intl.DateTimeFormat('es', { day: 'numeric', month: 'short' }).format(new Date(last.started_at))}
          </p>
          <p>
            {last.sets.map((set) => `${set.reps} × ${set.weight_kg} kg (${FEELING_LABELS[set.feeling]})`).join(' · ')}
          </p>
        </div>
      ) : null}

      <details className="rounded-control bg-surface-2 p-3">
        <summary className="cursor-pointer text-sm font-semibold text-text">Objetivos del ejercicio</summary>
        <div className="mt-3 grid grid-cols-1 gap-3 sm:grid-cols-2">
          <TargetStepper control={control} name={`${base}.target_sets`} label="Series" min={1} step={1} />
          <TargetStepper control={control} name={`${base}.rest_seconds`} label="Descanso" min={0} step={15} unit="s" />
          <TargetStepper control={control} name={`${base}.target_reps_min`} label="Repeticiones mínimas" min={1} step={1} />
          <TargetStepper control={control} name={`${base}.target_reps_max`} label="Repeticiones máximas" min={1} step={1} />
          <TargetStepper control={control} name={`${base}.target_weight_kg`} label="Peso objetivo" min={0} step={2.5} unit="kg" />
        </div>
      </details>

      <ol className="flex flex-col gap-3">
        {sets.fields.map((field, setIndex) => {
          const setNumber = setIndex + 1
          return (
            <li key={field.id} className="flex flex-col gap-3 rounded-control border border-border p-3">
              <div className="flex items-center justify-between">
                <Badge tone="accent">Serie {setNumber}</Badge>
                <Button variant="ghost" size="sm" aria-label={`Quitar serie ${setNumber}`} onClick={() => sets.remove(setIndex)}>
                  <Trash2 aria-hidden="true" size={16} />
                </Button>
              </div>
              <div className="flex flex-wrap gap-3">
                <TargetStepper control={control} name={`${base}.sets.${setIndex}.reps`} label={`Repeticiones serie ${setNumber}`} min={1} step={1} />
                <TargetStepper control={control} name={`${base}.sets.${setIndex}.weight_kg`} label={`Peso serie ${setNumber}`} min={0} step={2.5} unit="kg" />
              </div>
              <Controller
                control={control}
                name={`${base}.sets.${setIndex}.feeling`}
                render={({ field: feelingField, fieldState }) => (
                  <div className="flex flex-col gap-1.5">
                    <FeelingPicker value={feelingField.value || null} onChange={feelingField.onChange} />
                    {fieldState.error ? (
                      <p role="alert" className="text-sm text-neg">
                        {fieldState.error.message}
                      </p>
                    ) : null}
                  </div>
                )}
              />
              <Controller
                control={control}
                name={`${base}.sets.${setIndex}.comment`}
                render={({ field: commentField, fieldState }) => (
                  <div className="flex flex-col gap-1.5">
                    <TextInput
                      aria-label={`Comentario serie ${setNumber}`}
                      placeholder="Comentario (opcional)"
                      value={commentField.value}
                      onChange={commentField.onChange}
                      invalid={Boolean(fieldState.error)}
                    />
                    {fieldState.error ? <p role="alert" className="text-sm text-neg">{fieldState.error.message}</p> : null}
                  </div>
                )}
              />
            </li>
          )
        })}
      </ol>
      <SetsError control={control} name={`${base}.sets`} />
      <Button
        variant="soft"
        onClick={() => {
          const previous = getValues(`${base}.sets`).at(-1)
          sets.append({ reps: previous?.reps ?? exercise.target_reps_max, weight_kg: previous?.weight_kg ?? exercise.target_weight_kg, feeling: '', comment: '' })
        }}
      >
        <Plus aria-hidden="true" size={16} /> Agregar serie
      </Button>
    </section>
  )
}

function SetsError({ control, name }: { control: Control<WorkoutFormValues, unknown, WorkoutFormOutput>; name: `exercises.${number}.sets` }) {
  const { errors } = useFormState({ control, name })
  const exerciseIndex = Number(name.split('.')[1])
  const setsErrors = errors.exercises?.[exerciseIndex]?.sets
  const message = setsErrors?.root?.message ?? setsErrors?.message
  return message ? <Alert tone="neg">{message}</Alert> : null
}

type TargetStepperProps = {
  control: Control<WorkoutFormValues, unknown, WorkoutFormOutput>
  name: FieldPath<WorkoutFormValues>
  label: string
  min: number
  step: number
  unit?: string
}

/** NumberStepper conectado al formulario, con su error de campo. */
function TargetStepper({ control, name, label, min, step, unit }: TargetStepperProps) {
  return (
    <Controller
      control={control}
      name={name}
      render={({ field, fieldState }) => (
        <div className="flex flex-col gap-1.5">
          <NumberStepper label={label} value={Number(field.value)} onChange={field.onChange} min={min} step={step} unit={unit} />
          {fieldState.error ? (
            <p role="alert" className="text-sm text-neg">
              {fieldState.error.message}
            </p>
          ) : null}
        </div>
      )}
    />
  )
}
