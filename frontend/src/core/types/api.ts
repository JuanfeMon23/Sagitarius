// Tipos del contrato compartido (backend/openapi.json). Los de cada módulo viven en su feature.
export type Region = 'upper' | 'lower' | 'core' | 'full_body' | 'cardio'
export type DayFocus = 'upper' | 'lower' | 'core' | 'cardio' | 'full_body'
export type Feeling = 'muy_debil' | 'debil' | 'normal' | 'pesado' | 'muy_pesado'

export type ExerciseSummary = {
  id: string
  name_es: string
  name_en: string
  region: Region
  equipment: string | null
  primary_muscles: string[]
  images: string[]
}

export type Page<Item> = {
  items: Item[]
  total: number
  page: number
  page_size: number
}

export type ApiErrorBody = {
  code: string
  message: string
  details?: unknown
}
