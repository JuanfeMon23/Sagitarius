import { z } from 'zod'
import type { DayFocus } from '@/core/types/api'
import { DAY_FOCUS_LABELS } from '@/core/types/labels'

export const routineFormSchema = z.object({
  name: z.string().trim().min(1, 'Escribe un nombre').max(120, 'Máximo 120 caracteres'),
  description: z.string().trim().max(500, 'Máximo 500 caracteres'),
})
export type RoutineFormValues = z.infer<typeof routineFormSchema>

const dayFocusValues = Object.keys(DAY_FOCUS_LABELS) as [DayFocus, ...DayFocus[]]

export const dayFormSchema = z.object({
  name: z.string().trim().min(1, 'Escribe un nombre').max(120, 'Máximo 120 caracteres'),
  focus: z.enum(dayFocusValues),
})
export type DayFormValues = z.infer<typeof dayFormSchema>

export const targetsFormSchema = z
  .object({
    target_sets: z.number().int('Debe ser entero').min(1, 'Mínimo 1'),
    target_reps_min: z.number().int('Debe ser entero').min(1, 'Mínimo 1'),
    target_reps_max: z.number().int('Debe ser entero').min(1, 'Mínimo 1'),
    target_weight_kg: z.number().min(0, 'No puede ser negativo'),
    rest_seconds: z.number().int('Debe ser entero').min(0, 'No puede ser negativo'),
  })
  .refine((values) => values.target_reps_max >= values.target_reps_min, {
    path: ['target_reps_max'],
    message: 'El máximo no puede ser menor que el mínimo',
  })
export type TargetsFormValues = z.infer<typeof targetsFormSchema>
