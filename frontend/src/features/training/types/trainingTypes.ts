import type { DayFocus, ExerciseSummary, Feeling } from '@/core/types/api'

export type TrainingRoutine = { id: string; name: string; description: string | null }

export type TrainingRoutineDay = {
  id: string
  name: string
  focus: DayFocus
  exercises: { id: string }[]
}

export type TrainingRoutineDetail = TrainingRoutine & { days: TrainingRoutineDay[] }

export type TemplateLastSet = {
  set_number: number
  reps: number
  weight_kg: number
  feeling: Feeling
  comment: string | null
}

export type TemplateLast = {
  session_id: string
  started_at: string
  sets: TemplateLastSet[]
}

export type TemplateExercise = {
  exercise: ExerciseSummary
  position: number
  target_sets: number
  target_reps_min: number
  target_reps_max: number
  target_weight_kg: number | null
  rest_seconds: number
  notes: string | null
  last: TemplateLast | null
}

export type DayTemplate = {
  routine_day_id: string
  day_name: string
  day_focus: DayFocus
  exercises: TemplateExercise[]
}

export type SessionSetDetail = {
  id: string
  set_number: number
  reps: number
  weight_kg: number
  feeling: Feeling
  comment: string | null
  logged_at: string
}

export type SessionExerciseDetail = {
  id: string
  position: number
  exercise: ExerciseSummary
  sets: SessionSetDetail[]
  target: {
    target_sets: number | null
    target_reps_min: number | null
    target_reps_max: number | null
    target_weight_kg: number | null
    rest_seconds: number | null
    notes: string | null
  } | null
}

export type SessionDetail = {
  id: string
  routine_day_id: string | null
  day_name: string
  day_focus: DayFocus
  status: 'in_progress' | 'finished'
  started_at: string
  finished_at: string | null
  notes: string | null
  exercises: SessionExerciseDetail[]
}

/** Cuerpo de `POST /sessions/log` (con `routine_day_id`) y de `PUT /sessions/{id}/log` (sin él). */
export type WorkoutLogBody = {
  started_at: string
  finished_at?: string | null
  notes: string | null
  exercises: {
    exercise_id: string
    position: number
    target_sets: number
    target_reps_min: number
    target_reps_max: number
    target_weight_kg: number | null
    rest_seconds: number
    sets: { reps: number; weight_kg: number; feeling: Feeling; comment: string | null }[]
  }[]
}

export type WorkoutLogCreateBody = WorkoutLogBody & { routine_day_id: string }

