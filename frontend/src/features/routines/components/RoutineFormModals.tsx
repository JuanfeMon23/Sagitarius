'use client'

import { zodResolver } from '@hookform/resolvers/zod'
import { Controller, useForm } from 'react-hook-form'
import { Alert, Button, FormField, Modal, Select, TextInput, Textarea } from 'virgo'
import type { DayFocus } from '@/core/types/api'
import { DAY_FOCUS_LABELS } from '@/core/types/labels'
import { toUserMessage } from '@/core/utils/toUserMessage'
import { dayFormSchema, routineFormSchema, type DayFormValues, type RoutineFormValues } from '../schemas/routinesSchemas'

type FormModalProps<Values> = {
  open: boolean
  onClose: () => void
  onSubmit: (values: Values) => Promise<unknown>
}

export function RoutineFormModal({ open, onClose, onSubmit }: FormModalProps<RoutineFormValues>) {
  const form = useForm<RoutineFormValues>({
    resolver: zodResolver(routineFormSchema),
    defaultValues: { name: '', description: '' },
  })
  const { register, handleSubmit, reset, setError, formState } = form

  const submit = handleSubmit(async (values) => {
    try {
      await onSubmit(values)
      reset()
      onClose()
    } catch (error) {
      setError('root', { message: toUserMessage(error) })
    }
  })

  return (
    <Modal
      open={open}
      onClose={onClose}
      title="Nueva rutina"
      footer={
        <>
          <Button variant="soft" onClick={onClose}>Cancelar</Button>
          <Button type="submit" form="routine-form" loading={formState.isSubmitting}>Crear rutina</Button>
        </>
      }
    >
      <form id="routine-form" onSubmit={submit} noValidate className="flex flex-col gap-4">
        {formState.errors.root ? <Alert tone="neg">{formState.errors.root.message}</Alert> : null}
        <FormField label="Nombre" error={formState.errors.name?.message}>
          {(control) => <TextInput {...control} placeholder="Ej. Empuje / Tirón / Pierna" {...register('name')} />}
        </FormField>
        <FormField label="Descripción (opcional)" error={formState.errors.description?.message}>
          {(control) => <Textarea {...control} rows={3} {...register('description')} />}
        </FormField>
      </form>
    </Modal>
  )
}

export function DayFormModal({ open, onClose, onSubmit }: FormModalProps<DayFormValues>) {
  const { register, control, handleSubmit, reset, setError, formState } = useForm<DayFormValues>({
    resolver: zodResolver(dayFormSchema),
    defaultValues: { name: '', focus: 'lower' },
  })

  const submit = handleSubmit(async (values) => {
    try {
      await onSubmit(values)
      reset()
      onClose()
    } catch (error) {
      setError('root', { message: toUserMessage(error) })
    }
  })

  return (
    <Modal
      open={open}
      onClose={onClose}
      title="Nuevo día"
      footer={
        <>
          <Button variant="soft" onClick={onClose}>Cancelar</Button>
          <Button type="submit" form="day-form" loading={formState.isSubmitting}>Agregar día</Button>
        </>
      }
    >
      <form id="day-form" onSubmit={submit} noValidate className="flex flex-col gap-4">
        {formState.errors.root ? <Alert tone="neg">{formState.errors.root.message}</Alert> : null}
        <FormField label="Nombre del día" error={formState.errors.name?.message}>
          {(controlProps) => <TextInput {...controlProps} placeholder="Ej. Día de pierna" {...register('name')} />}
        </FormField>
        <FormField label="Enfoque" hint="Define qué ejercicios se pueden agregar al día.">
          {(controlProps) => (
            <Controller
              control={control}
              name="focus"
              render={({ field }) => (
                <Select {...controlProps} value={field.value} onChange={(event) => field.onChange(event.target.value as DayFocus)}>
                  {Object.entries(DAY_FOCUS_LABELS).map(([value, label]) => (
                    <option key={value} value={value}>
                      {label}
                    </option>
                  ))}
                </Select>
              )}
            />
          )}
        </FormField>
      </form>
    </Modal>
  )
}
