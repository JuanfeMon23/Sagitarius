import type { ApiErrorBody } from '../types/api'

export class ApiRequestError extends Error {
  readonly status: number
  readonly code: string
  readonly details: unknown

  constructor(status: number, code: string, message: string, details?: unknown) {
    super(message)
    this.name = 'ApiRequestError'
    this.status = status
    this.code = code
    this.details = details
  }
}

type QueryValue = string | number | boolean | null | undefined

type RequestOptions = {
  method?: 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE'
  body?: unknown
  query?: Record<string, QueryValue>
  signal?: AbortSignal
}

export function resolveApiBase(): string {
  return `${process.env.NEXT_PUBLIC_API_BASE ?? ''}/api/v1`
}

function buildQueryString(query: Record<string, QueryValue> | undefined): string {
  if (!query) return ''
  const params = new URLSearchParams()
  for (const [key, value] of Object.entries(query)) {
    if (value === undefined || value === null || value === '') continue
    params.set(key, String(value))
  }
  const text = params.toString()
  return text ? `?${text}` : ''
}

function parseErrorBody(payload: unknown): ApiErrorBody | null {
  if (typeof payload !== 'object' || payload === null) return null
  const candidate = payload as Record<string, unknown>
  if (typeof candidate.code === 'string' && typeof candidate.message === 'string') {
    return { code: candidate.code, message: candidate.message, details: candidate.details }
  }
  if (Array.isArray(candidate.detail)) {
    return { code: 'request_validation', message: 'Revisa los datos enviados.', details: candidate.detail }
  }
  return null
}

export async function apiClient<Result>(path: string, options: RequestOptions = {}): Promise<Result> {
  const { method = 'GET', body, query, signal } = options
  let httpResponse: Response
  try {
    httpResponse = await fetch(`${resolveApiBase()}${path}${buildQueryString(query)}`, {
      method,
      signal,
      headers: body === undefined ? undefined : { 'Content-Type': 'application/json' },
      body: body === undefined ? undefined : JSON.stringify(body),
    })
  } catch {
    throw new ApiRequestError(0, 'network_error', 'No se pudo conectar con el servidor.')
  }
  if (httpResponse.status === 204) return undefined as Result
  const payload: unknown = await httpResponse.json().catch(() => null)
  if (!httpResponse.ok) {
    const parsed = parseErrorBody(payload)
    throw new ApiRequestError(
      httpResponse.status,
      parsed?.code ?? 'unknown_error',
      parsed?.message ?? 'Ocurrió un error inesperado.',
      parsed?.details,
    )
  }
  return payload as Result
}
