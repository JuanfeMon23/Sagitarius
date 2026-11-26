'use client'

import { zodResolver } from '@hookform/resolvers/zod'
import { Controller, useForm } from 'react-hook-form'
import { NumberStepper } from 'virgo'
import { targetsFormSchema, type TargetsFormValues } from '../schemas/routinesSchemas'

export const DEFAULT_TARGETS: TargetsFormValues = {
  target_sets: 3,
  target_reps_min: 8,
  target_reps_max: 12,
  target_weight_kg: 0,
  rest_seconds: 90,
}

type RoutineTargetsFormProps = {
  /** Id del `<form>`: permite enviarlo desde un botón en el pie del modal. */
  formId: string
  defaultValues: TargetsFormValues
  onSubmit: (values: TargetsFormValues) => void
}

export function RoutineTargetsForm({ formId, defaultValues, onSubmit }: RoutineTargetsFormProps) {
  const { control, handleSubmit } = useForm<TargetsFormValues>({
    resolver: zodResolver(targetsFormSchema),
    defaultValues,
  })

  return (
    <form id={formId} onSubmit={handleSubmit(onSubmit)} noValidate className="grid grid-cols-1 gap-4 sm:grid-cols-2">
      <TargetStepper control={control} name="target_sets" label="Series" min={1} step={1} />
      <TargetStepper control={control} name="rest_seconds" label="Descanso" min={0} step={15} unit="s" />
      <TargetStepper control={control} name="target_reps_min" label="Repeticiones mínimas" min={1} step={1} />
      <TargetStepper control={control} name="target_reps_max" label="Repeticiones máximas" min={1} step={1} />
      <TargetStepper control={control} name="target_weight_kg" label="Peso objetivo" min={0} step={2.5} unit="kg" />
    </form>
  )
}

type TargetStepperProps = {
  control: ReturnType<typeof useForm<TargetsFormValues>>['control']
  name: keyof TargetsFormValues
  label: string
  min: number
  step: number
  unit?: string
}

function TargetStepper({ control, name, label, min, step, unit }: TargetStepperProps) {
  return (
    <Controller
      control={control}
      name={name}
      render={({ field, fieldState }) => (
        <div className="flex flex-col gap-1.5">
          <NumberStepper label={label} value={field.value} onChange={field.onChange} min={min} step={step} unit={unit} />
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
