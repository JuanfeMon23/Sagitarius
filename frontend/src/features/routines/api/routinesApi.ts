import { apiClient } from '@/core/api/apiClient'
import type { DayFocus, ExerciseSummary, Page } from '@/core/types/api'
import type {
  DayCreatePayload,
  DayExercise,
  DayExerciseCreatePayload,
  DayExerciseTargets,
  Routine,
  RoutineCreatePayload,
  RoutineDay,
  RoutineDetail,
  RoutineUpdatePayload,
} from '../types/routinesTypes'

export const routinesKeys = {
  all: ['routines'] as const,
  list: (includeArchived: boolean) => [...routinesKeys.all, 'list', includeArchived] as const,
  detail: (routineId: string) => [...routinesKeys.all, 'detail', routineId] as const,
  pickerResults: (focus: DayFocus, q: string, page: number) => [...routinesKeys.all, 'picker', focus, q, page] as const,
}

export const PICKER_PAGE_SIZE = 20

export const fetchRoutines = (includeArchived: boolean): Promise<Routine[]> =>
  apiClient('/routines', { query: { include_archived: includeArchived } })

export const fetchRoutine = (routineId: string): Promise<RoutineDetail> => apiClient(`/routines/${routineId}`)

export const createRoutine = (payload: RoutineCreatePayload): Promise<Routine> =>
  apiClient('/routines', { method: 'POST', body: payload })

export const updateRoutine = (routineId: string, payload: RoutineUpdatePayload): Promise<Routine> =>
  apiClient(`/routines/${routineId}`, { method: 'PATCH', body: payload })

export const createDay = (routineId: string, payload: DayCreatePayload): Promise<RoutineDay> =>
  apiClient(`/routines/${routineId}/days`, { method: 'POST', body: payload })

export const deleteDay = (routineId: string, dayId: string): Promise<void> =>
  apiClient(`/routines/${routineId}/days/${dayId}`, { method: 'DELETE' })

export const addDayExercise = (routineId: string, dayId: string, payload: DayExerciseCreatePayload): Promise<DayExercise> =>
  apiClient(`/routines/${routineId}/days/${dayId}/exercises`, { method: 'POST', body: payload })

export const updateDayExercise = (
  routineId: string,
  dayId: string,
  dayExerciseId: string,
  payload: Partial<DayExerciseTargets>,
): Promise<DayExercise> =>
  apiClient(`/routines/${routineId}/days/${dayId}/exercises/${dayExerciseId}`, { method: 'PATCH', body: payload })

export const removeDayExercise = (routineId: string, dayId: string, dayExerciseId: string): Promise<void> =>
  apiClient(`/routines/${routineId}/days/${dayId}/exercises/${dayExerciseId}`, { method: 'DELETE' })

export const reorderDayExercises = (routineId: string, dayId: string, ids: string[]): Promise<unknown> =>
  apiClient(`/routines/${routineId}/days/${dayId}/exercises/order`, { method: 'PUT', body: { ids } })

/** Ejercicios compatibles con el enfoque del día: el filtro lo aplica la API con `focus`. */
export const fetchCompatibleExercises = (focus: DayFocus, q: string, page: number): Promise<Page<ExerciseSummary>> =>
  apiClient('/exercises', { query: { focus, q, page, page_size: PICKER_PAGE_SIZE } })
