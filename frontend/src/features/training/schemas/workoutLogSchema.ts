import { z } from 'zod'
import type { ExerciseSummary, Feeling } from '@/core/types/api'
import { FEELING_ORDER } from '@/core/types/labels'
import type {
  DayTemplate,
  SessionDetail,
  TemplateExercise,
  TemplateLast,
  WorkoutLogBody,
} from '../types/trainingTypes'


const setSchema = z.object({
  reps: z.number().int('Debe ser un número entero').min(1, 'Mínimo 1 repetición').max(1000, 'Máximo 1000'),
  weight_kg: z.number().min(0, 'El peso no puede ser negativo').max(9999.99, 'Máximo 9999.99'),
  /** Vacío hasta que el usuario elige una sensación. */
  feeling: z
    .custom<Feeling | ''>((value) => value === '' || FEELING_ORDER.some((feeling) => feeling === value))
    .refine((value) => value !== '', 'Elige una sensación'),
  comment: z.string().max(500, 'Máximo 500 caracteres'),
})

const exerciseSchema = z
  .object({
    exercise_id: z.string(),
    exercise: z.custom<ExerciseSummary>(),
    last: z.custom<TemplateLast | null>(),
    target_sets: z.number().int('Debe ser entero').min(1, 'Mínimo 1').max(100, 'Máximo 100'),
    target_reps_min: z.number().int('Debe ser entero').min(1, 'Mínimo 1').max(1000, 'Máximo 1000'),
    target_reps_max: z.number().int('Debe ser entero').min(1, 'Mínimo 1').max(1000, 'Máximo 1000'),
    target_weight_kg: z.number().min(0, 'No puede ser negativo').max(9999.99, 'Máximo 9999.99'),
    rest_seconds: z.number().int('Debe ser entero').min(0, 'No puede ser negativo').max(3600, 'Máximo 3600'),
    sets: z.array(setSchema).min(1, 'Registra al menos una serie o quita el ejercicio'),
  })
  .refine((values) => values.target_reps_max >= values.target_reps_min, {
    path: ['target_reps_max'],
    message: 'El máximo no puede ser menor que el mínimo',
  })

export const workoutFormSchema = z.object({
  started_at: z
    .string()
    .min(1, 'Indica la fecha y la hora')
    .refine((value) => !Number.isNaN(new Date(value).getTime()), 'Fecha no válida')
    .refine((value) => new Date(value).getTime() <= Date.now(), 'No puede ser una fecha futura'),
  notes: z.string().max(1000, 'Máximo 1000 caracteres'),
  exercises: z.array(exerciseSchema).min(1, 'Agrega al menos un ejercicio'),
})

/** Valores del formulario (hora local sin zona en `started_at`, sensación vacía hasta elegirla). */
export type WorkoutFormValues = z.input<typeof workoutFormSchema>
export type WorkoutFormOutput = z.output<typeof workoutFormSchema>
export type ExerciseFormValues = WorkoutFormValues['exercises'][number]
export type SetFormValues = ExerciseFormValues['sets'][number]

export const DEFAULT_NEW_EXERCISE_TARGETS = {
  target_sets: 3,
  target_reps_min: 8,
  target_reps_max: 12,
  target_weight_kg: 0,
  rest_seconds: 90,
}

const pad = (value: number) => String(value).padStart(2, '0')

/** Fecha local en formato de `datetime-local`. */
export function formatDateTimeLocal(date: Date): string {
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}T${pad(date.getHours())}:${pad(date.getMinutes())}`
}

/** Series iniciales: N filas = `target_sets`, con los valores de la última vez si existen o los objetivos. */
export function buildInitialSets(
  targets: Pick<ExerciseFormValues, 'target_sets' | 'target_reps_max' | 'target_weight_kg'>,
  last: TemplateLast | null,
): SetFormValues[] {
  return Array.from({ length: targets.target_sets }, (_unused, index) => {
    const reference = last?.sets[index] ?? last?.sets.at(-1)
    return {
      reps: reference?.reps ?? targets.target_reps_max,
      weight_kg: reference?.weight_kg ?? targets.target_weight_kg,
      feeling: '' as const,
      comment: '',
    }
  })
}

function buildExerciseFromTemplate(templateExercise: TemplateExercise): ExerciseFormValues {
  const targets = {
    target_sets: templateExercise.target_sets,
    target_reps_min: templateExercise.target_reps_min,
    target_reps_max: templateExercise.target_reps_max,
    target_weight_kg: templateExercise.target_weight_kg ?? 0,
    rest_seconds: templateExercise.rest_seconds,
  }
  return {
    exercise_id: templateExercise.exercise.id,
    exercise: templateExercise.exercise,
    last: templateExercise.last,
    ...targets,
    sets: buildInitialSets(targets, templateExercise.last),
  }
}

export function buildExerciseFromPicker(exercise: ExerciseSummary): ExerciseFormValues {
  return {
    exercise_id: exercise.id,
    exercise,
    last: null,
    ...DEFAULT_NEW_EXERCISE_TARGETS,
    sets: buildInitialSets(DEFAULT_NEW_EXERCISE_TARGETS, null),
  }
}

export function buildValuesFromTemplate(template: DayTemplate, now: Date): WorkoutFormValues {
  return {
    started_at: formatDateTimeLocal(now),
    notes: '',
    exercises: template.exercises.map(buildExerciseFromTemplate),
  }
}

export function buildValuesFromSession(session: SessionDetail): WorkoutFormValues {
  return {
    started_at: formatDateTimeLocal(new Date(session.started_at)),
    notes: session.notes ?? '',
    exercises: session.exercises.map((sessionExercise) => {
      const target = sessionExercise.target
      return {
        exercise_id: sessionExercise.exercise.id,
        exercise: sessionExercise.exercise,
        last: null,
        target_sets: target?.target_sets ?? sessionExercise.sets.length,
        target_reps_min: target?.target_reps_min ?? 1,
        target_reps_max: target?.target_reps_max ?? 1,
        target_weight_kg: target?.target_weight_kg ?? 0,
        rest_seconds: target?.rest_seconds ?? 0,
        sets: sessionExercise.sets.map((set) => ({
          reps: set.reps,
          weight_kg: set.weight_kg,
          feeling: set.feeling,
          comment: set.comment ?? '',
        })),
      }
    }),
  }
}

/** Valores validados del formulario → cuerpo de la API (fecha con zona, objetivos editados). */
export function buildLogBody(values: WorkoutFormValues): WorkoutLogBody {
  return {
    started_at: new Date(values.started_at).toISOString(),
    notes: values.notes.trim() || null,
    exercises: values.exercises.map((exercise, index) => ({
      exercise_id: exercise.exercise_id,
      position: index + 1,
      target_sets: exercise.target_sets,
      target_reps_min: exercise.target_reps_min,
      target_reps_max: exercise.target_reps_max,
      target_weight_kg: exercise.target_weight_kg || null,
      rest_seconds: exercise.rest_seconds,
      sets: exercise.sets.map((set) => ({
        reps: set.reps,
        weight_kg: set.weight_kg,
        feeling: set.feeling as Feeling,
        comment: set.comment.trim() || null,
      })),
    })),
  }
}
