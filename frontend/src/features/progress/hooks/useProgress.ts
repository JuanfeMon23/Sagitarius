'use client'

import { keepPreviousData, useQuery } from '@tanstack/react-query'
import { fetchExerciseProgress, fetchSessionHistory, progressKeys } from '../api/progressApi'

export function useSessionHistory(page: number) {
  return useQuery({
    queryKey: progressKeys.history(page),
    queryFn: () => fetchSessionHistory(page),
    placeholderData: keepPreviousData,
  })
}

export function useExerciseProgress(exerciseId: string) {
  return useQuery({ queryKey: progressKeys.exercise(exerciseId), queryFn: () => fetchExerciseProgress(exerciseId) })
}
