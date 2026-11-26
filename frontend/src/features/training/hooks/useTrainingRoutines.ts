'use client'

import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import {
  createWorkoutLog,
  fetchDayTemplate,
  fetchSessionDetail,
  fetchTrainingRoutineDays,
  fetchTrainingRoutines,
  trainingKeys,
  updateWorkoutLog,
} from '../api/trainingApi'
import type { WorkoutLogBody, WorkoutLogCreateBody } from '../types/trainingTypes'

export function useTrainingRoutines() {
  return useQuery({ queryKey: trainingKeys.routines(), queryFn: fetchTrainingRoutines })
}

export function useTrainingRoutineDays(routineId: string | null) {
  return useQuery({
    queryKey: trainingKeys.routineDays(routineId ?? ''),
    queryFn: () => fetchTrainingRoutineDays(routineId ?? ''),
    enabled: routineId !== null,
  })
}

export function useDayTemplate(routineId: string, dayId: string) {
  return useQuery({
    queryKey: trainingKeys.template(routineId, dayId),
    queryFn: () => fetchDayTemplate(routineId, dayId),
    // La plantilla precarga el formulario: no se refresca mientras se llena.
    staleTime: Infinity,
    gcTime: 0,
  })
}

export function useSessionDetail(sessionId: string) {
  return useQuery({ queryKey: trainingKeys.session(sessionId), queryFn: () => fetchSessionDetail(sessionId) })
}

/** Registrar o editar una sesión cambia el historial, el progreso y las plantillas («última vez»): se invalida todo. */
function useWorkoutLogMutation<Variables>(mutationFn: (variables: Variables) => ReturnType<typeof createWorkoutLog>) {
  const queryClient = useQueryClient()
  return useMutation({ mutationFn, onSuccess: () => queryClient.invalidateQueries() })
}

export const useCreateWorkoutLog = () => useWorkoutLogMutation((body: WorkoutLogCreateBody) => createWorkoutLog(body))

export const useUpdateWorkoutLog = (sessionId: string) =>
  useWorkoutLogMutation((body: WorkoutLogBody) => updateWorkoutLog(sessionId, body))
