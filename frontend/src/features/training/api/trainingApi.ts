import { apiClient } from '@/core/api/apiClient'
import type { TrainingRoutine, TrainingRoutineDetail } from '../types/trainingTypes'

export const trainingKeys = {
  all: ['training'] as const,
  routines: () => [...trainingKeys.all, 'routines'] as const,
  routineDays: (routineId: string) => [...trainingKeys.all, 'routine-days', routineId] as const,
}

export const fetchTrainingRoutines = (): Promise<TrainingRoutine[]> => apiClient('/routines')

export const fetchTrainingRoutineDays = (routineId: string): Promise<TrainingRoutineDetail> =>
  apiClient(`/routines/${routineId}`)
