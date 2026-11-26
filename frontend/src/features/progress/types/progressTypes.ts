import type { DayFocus, ExerciseSummary, Feeling, Page } from '@/core/types/api'

export type SessionSummary = {
  id: string
  day_name: string
  day_focus: DayFocus
  status: 'in_progress' | 'finished'
  started_at: string
  finished_at: string | null
  notes: string | null
  exercise_count: number
  set_count: number
  total_volume_kg: number
}

export type SessionHistoryPage = Page<SessionSummary>

export type ExerciseSessionPoint = {
  session_id: string
  started_at: string
  day_name: string
  max_weight_kg: number
  estimated_one_rep_max_kg: number
  volume_kg: number
  sets_count: number
  feelings: Partial<Record<Feeling, number>>
}

export type ExerciseProgress = {
  exercise: ExerciseSummary
  sessions: ExerciseSessionPoint[]
}
