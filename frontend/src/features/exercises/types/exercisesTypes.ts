import type { ExerciseSummary, Region } from '@/core/types/api'

export type ExerciseDetail = ExerciseSummary & {
  slug: string
  category: string | null
  level: string | null
  secondary_muscles: string[]
  instructions: string[]
  is_active: boolean
  source: 'free_exercise_db' | 'custom'
}

export type ExercisesListParams = {
  page: number
  q: string
  region: Region | ''
  equipment: string
}
