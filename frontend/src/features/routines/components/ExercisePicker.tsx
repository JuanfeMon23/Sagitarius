'use client'

import { Search } from 'lucide-react'
import { useState } from 'react'
import { EmptyState, TextInput } from 'virgo'
import { UiExerciseCard } from '@/core/components/ui/UiExerciseCard'
import { UiPagination } from '@/core/components/ui/UiPagination'
import { UiQueryBoundary } from '@/core/components/ui/UiQueryBoundary'
import { useDebouncedValue } from '@/core/hooks/useDebouncedValue'
import type { DayFocus, ExerciseSummary } from '@/core/types/api'
import { DAY_FOCUS_LABELS } from '@/core/types/labels'
import { PICKER_PAGE_SIZE } from '../api/routinesApi'
import { useCompatibleExercises } from '../hooks/useRoutines'

type ExercisePickerProps = {
  /** Enfoque del día: la API devuelve solo los ejercicios compatibles. */
  focus: DayFocus
  onSelect: (exercise: ExerciseSummary) => void
}

export function ExercisePicker({ focus, onSelect }: ExercisePickerProps) {
  const [searchText, setSearchText] = useState('')
  const [page, setPage] = useState(1)
  const q = useDebouncedValue(searchText.trim())
  const query = useCompatibleExercises(focus, q, page)

  return (
    <div className="flex flex-col gap-3">
      <p className="text-sm text-muted">Compatibles con «{DAY_FOCUS_LABELS[focus]}»</p>
      <TextInput
        type="search"
        aria-label="Buscar ejercicio"
        placeholder="Buscar ejercicio"
        icon={<Search size={18} />}
        value={searchText}
        onChange={(event) => {
          setSearchText(event.target.value)
          setPage(1)
        }}
      />
      <UiQueryBoundary isPending={query.isPending} error={query.error} onRetry={() => void query.refetch()}>
        {query.data && query.data.items.length === 0 ? (
          <EmptyState title="Sin resultados" description="No hay ejercicios compatibles con esa búsqueda." />
        ) : (
          <ul className={query.isPlaceholderData ? 'flex flex-col gap-2 opacity-60' : 'flex flex-col gap-2'}>
            {query.data?.items.map((exercise) => (
              <li key={exercise.id}>
                <button
                  type="button"
                  onClick={() => onSelect(exercise)}
                  className="w-full rounded-card border border-border bg-surface p-3 text-left transition hover:bg-surface-2 focus-visible:outline-2 focus-visible:outline-accent"
                >
                  <UiExerciseCard exercise={exercise} />
                </button>
              </li>
            ))}
          </ul>
        )}
        {query.data ? (
          <UiPagination page={page} pageSize={PICKER_PAGE_SIZE} total={query.data.total} onPageChange={setPage} />
        ) : null}
      </UiQueryBoundary>
    </div>
  )
}
