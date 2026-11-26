import { apiClient } from '@/core/api/apiClient'
import type { ExerciseSummary, Page } from '@/core/types/api'
import type { ExerciseDetail, ExercisesListParams } from '../types/exercisesTypes'

export const exercisesKeys = {
  all: ['exercises'] as const,
  list: (params: ExercisesListParams) => [...exercisesKeys.all, 'list', params] as const,
  detail: (exerciseId: string) => [...exercisesKeys.all, 'detail', exerciseId] as const,
}

export const EXERCISES_PAGE_SIZE = 20

export function fetchExercises(params: ExercisesListParams): Promise<Page<ExerciseSummary>> {
  return apiClient('/exercises', {
    query: { page: params.page, page_size: EXERCISES_PAGE_SIZE, q: params.q, region: params.region, equipment: params.equipment },
  })
}

export function fetchExercise(exerciseId: string): Promise<ExerciseDetail> {
  return apiClient(`/exercises/${exerciseId}`)
}
