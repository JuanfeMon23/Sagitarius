'use client'

import { keepPreviousData, useQuery } from '@tanstack/react-query'
import { apiClient } from '../api/apiClient'
import type { DayFocus, ExerciseSummary, Page } from '../types/api'

export const EXERCISE_PICKER_PAGE_SIZE = 20

/** Ejercicios compatibles con el enfoque del día: el filtro lo aplica la API con `focus`. */
export function useCompatibleExercises(focus: DayFocus, q: string, page: number) {
  return useQuery({
    queryKey: ['exercise-picker', focus, q, page] as const,
    queryFn: (): Promise<Page<ExerciseSummary>> =>
      apiClient('/exercises', { query: { focus, q, page, page_size: EXERCISE_PICKER_PAGE_SIZE } }),
    placeholderData: keepPreviousData,
  })
}
