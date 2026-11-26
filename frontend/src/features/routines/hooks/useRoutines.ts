'use client'

import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import type { DayFocus } from '@/core/types/api'
import {
  addDayExercise,
  createDay,
  createRoutine,
  deleteDay,
  fetchCompatibleExercises,
  fetchRoutine,
  fetchRoutines,
  removeDayExercise,
  reorderDayExercises,
  routinesKeys,
  updateDayExercise,
  updateRoutine,
} from '../api/routinesApi'
import type {
  DayCreatePayload,
  DayExerciseCreatePayload,
  DayExerciseTargets,
  RoutineCreatePayload,
  RoutineUpdatePayload,
} from '../types/routinesTypes'

export function useRoutines(includeArchived: boolean) {
  return useQuery({ queryKey: routinesKeys.list(includeArchived), queryFn: () => fetchRoutines(includeArchived) })
}

export function useRoutine(routineId: string) {
  return useQuery({ queryKey: routinesKeys.detail(routineId), queryFn: () => fetchRoutine(routineId) })
}

export function useCompatibleExercises(focus: DayFocus, q: string, page: number) {
  return useQuery({
    queryKey: routinesKeys.pickerResults(focus, q, page),
    queryFn: () => fetchCompatibleExercises(focus, q, page),
    placeholderData: keepPreviousData,
  })
}

/** Mutación que invalida todo lo de rutinas al terminar. */
function useRoutinesMutation<Variables, Result>(mutationFn: (variables: Variables) => Promise<Result>) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: routinesKeys.all }),
  })
}

export const useCreateRoutine = () => useRoutinesMutation((payload: RoutineCreatePayload) => createRoutine(payload))

export const useUpdateRoutine = () =>
  useRoutinesMutation((variables: { routineId: string; payload: RoutineUpdatePayload }) =>
    updateRoutine(variables.routineId, variables.payload),
  )

export const useCreateDay = (routineId: string) =>
  useRoutinesMutation((payload: DayCreatePayload) => createDay(routineId, payload))

export const useDeleteDay = (routineId: string) => useRoutinesMutation((dayId: string) => deleteDay(routineId, dayId))

export const useAddDayExercise = (routineId: string, dayId: string) =>
  useRoutinesMutation((payload: DayExerciseCreatePayload) => addDayExercise(routineId, dayId, payload))

export const useUpdateDayExercise = (routineId: string, dayId: string) =>
  useRoutinesMutation((variables: { dayExerciseId: string; payload: Partial<DayExerciseTargets> }) =>
    updateDayExercise(routineId, dayId, variables.dayExerciseId, variables.payload),
  )

export const useRemoveDayExercise = (routineId: string, dayId: string) =>
  useRoutinesMutation((dayExerciseId: string) => removeDayExercise(routineId, dayId, dayExerciseId))

export const useReorderDayExercises = (routineId: string, dayId: string) =>
  useRoutinesMutation((ids: string[]) => reorderDayExercises(routineId, dayId, ids))
