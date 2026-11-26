import type { DayFocus, ExerciseSummary } from '@/core/types/api'

export type Routine = {
  id: string
  name: string
  description: string | null
  is_archived: boolean
  created_at: string
  updated_at: string
}

export type DayExercise = {
  id: string
  position: number
  exercise: ExerciseSummary
  target_sets: number
  target_reps_min: number
  target_reps_max: number
  target_weight_kg: number | null
  rest_seconds: number
  notes: string | null
}

export type RoutineDay = {
  id: string
  routine_id: string
  name: string
  focus: DayFocus
  position: number
  exercises: DayExercise[]
}

export type RoutineDetail = Routine & { days: RoutineDay[] }

export type RoutineCreatePayload = { name: string; description?: string | null }
export type RoutineUpdatePayload = { name?: string; description?: string | null; is_archived?: boolean }
export type DayCreatePayload = { name: string; focus: DayFocus }
export type DayExerciseTargets = {
  target_sets: number
  target_reps_min: number
  target_reps_max: number
  target_weight_kg: number
  rest_seconds: number
}
export type DayExerciseCreatePayload = DayExerciseTargets & { exercise_id: string }
