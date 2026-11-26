'use client'

import { keepPreviousData, useQuery } from '@tanstack/react-query'
import { exercisesKeys, fetchExercise, fetchExercises } from '../api/exercisesApi'
import type { ExercisesListParams } from '../types/exercisesTypes'

export function useExercises(params: ExercisesListParams) {
  return useQuery({
    queryKey: exercisesKeys.list(params),
    queryFn: () => fetchExercises(params),
    placeholderData: keepPreviousData,
  })
}

export function useExercise(exerciseId: string) {
  return useQuery({ queryKey: exercisesKeys.detail(exerciseId), queryFn: () => fetchExercise(exerciseId) })
}
