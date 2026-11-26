import type { DayFocus } from '@/core/types/api'

export type TrainingRoutine = { id: string; name: string; description: string | null }

export type TrainingRoutineDay = {
  id: string
  name: string
  focus: DayFocus
  exercises: { id: string }[]
}

export type TrainingRoutineDetail = TrainingRoutine & { days: TrainingRoutineDay[] }
