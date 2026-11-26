import { apiClient } from '@/core/api/apiClient'
import type {
  DayTemplate,
  SessionDetail,
  TrainingRoutine,
  TrainingRoutineDetail,
  WorkoutLogBody,
  WorkoutLogCreateBody,
} from '../types/trainingTypes'

export const trainingKeys = {
  all: ['training'] as const,
  routines: () => [...trainingKeys.all, 'routines'] as const,
  routineDays: (routineId: string) => [...trainingKeys.all, 'routine-days', routineId] as const,
  template: (routineId: string, dayId: string) => [...trainingKeys.all, 'template', routineId, dayId] as const,
  session: (sessionId: string) => [...trainingKeys.all, 'session', sessionId] as const,
}

export const fetchTrainingRoutines = (): Promise<TrainingRoutine[]> => apiClient('/routines')

export const fetchTrainingRoutineDays = (routineId: string): Promise<TrainingRoutineDetail> =>
  apiClient(`/routines/${routineId}`)

export const fetchDayTemplate = (routineId: string, dayId: string): Promise<DayTemplate> =>
  apiClient(`/routines/${routineId}/days/${dayId}/template`)

export const fetchSessionDetail = (sessionId: string): Promise<SessionDetail> => apiClient(`/sessions/${sessionId}`)

export const createWorkoutLog = (body: WorkoutLogCreateBody): Promise<SessionDetail> =>
  apiClient('/sessions/log', { method: 'POST', body })

export const updateWorkoutLog = (sessionId: string, body: WorkoutLogBody): Promise<SessionDetail> =>
  apiClient(`/sessions/${sessionId}/log`, { method: 'PUT', body })
