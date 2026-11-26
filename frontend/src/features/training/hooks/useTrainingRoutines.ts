'use client'

import { useQuery } from '@tanstack/react-query'
import { fetchTrainingRoutineDays, fetchTrainingRoutines, trainingKeys } from '../api/trainingApi'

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
