import { ApiRequestError } from '../api/apiClient'

export type ApiFieldError = { field: string; message: string }

/** Extrae `details:[{field,message}]` de un error de la API para asignarlo a campos del formulario. */
export function toFieldErrors(error: unknown): ApiFieldError[] {
  if (!(error instanceof ApiRequestError) || !Array.isArray(error.details)) return []
  return error.details.flatMap((detail: unknown) => {
    if (typeof detail !== 'object' || detail === null) return []
    const { field, message } = detail as Record<string, unknown>
    if (typeof field !== 'string' || typeof message !== 'string') return []
    return [{ field: field.replace(/^body\./, ''), message }]
  })
}
