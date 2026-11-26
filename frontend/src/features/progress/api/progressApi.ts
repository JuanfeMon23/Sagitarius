import { apiClient } from '@/core/api/apiClient'
import type { ExerciseProgress, SessionHistoryPage } from '../types/progressTypes'

export const progressKeys = {
  all: ['progress'] as const,
  history: (page: number) => [...progressKeys.all, 'history', page] as const,
  exercise: (exerciseId: string) => [...progressKeys.all, 'exercise', exerciseId] as const,
}

export const HISTORY_PAGE_SIZE = 20

export const fetchSessionHistory = (page: number): Promise<SessionHistoryPage> =>
  apiClient('/sessions', { query: { page, page_size: HISTORY_PAGE_SIZE } })

export const fetchExerciseProgress = (exerciseId: string): Promise<ExerciseProgress> =>
  apiClient(`/progress/exercises/${exerciseId}`)
