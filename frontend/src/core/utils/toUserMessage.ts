import { ApiRequestError } from '../api/apiClient'

export function toUserMessage(error: unknown): string {
  if (error instanceof ApiRequestError) return error.message
  return 'Ocurrió un error inesperado. Inténtalo de nuevo.'
}
