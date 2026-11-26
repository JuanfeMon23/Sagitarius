'use client'

import { Search } from 'lucide-react'
import Link from 'next/link'
import { useState } from 'react'
import { Card, EmptyState, PageHeader, Select, TextInput } from 'virgo'
import { UiExerciseCard } from '@/core/components/ui/UiExerciseCard'
import { UiPagination } from '@/core/components/ui/UiPagination'
import { UiQueryBoundary } from '@/core/components/ui/UiQueryBoundary'
import { useDebouncedValue } from '@/core/hooks/useDebouncedValue'
import type { Region } from '@/core/types/api'
import { EQUIPMENT_LABELS, REGION_LABELS } from '@/core/types/labels'
import { EXERCISES_PAGE_SIZE } from '../api/exercisesApi'
import { useExercises } from '../hooks/useExercises'

export function ExercisesCatalog() {
  const [searchText, setSearchText] = useState('')
  const [region, setRegion] = useState<Region | ''>('')
  const [equipment, setEquipment] = useState('')
  const [page, setPage] = useState(1)
  const q = useDebouncedValue(searchText.trim())
  const query = useExercises({ page, q, region, equipment })

  return (
    <>
      <PageHeader title="Ejercicios" subtitle="Catálogo con instrucciones e imágenes" />
      <div className="flex flex-col gap-3 sm:flex-row">
        <div className="flex-1">
          <TextInput
            aria-label="Buscar ejercicio"
            placeholder="Buscar ejercicio"
            icon={<Search size={18} />}
            value={searchText}
            onChange={(event) => {
              setSearchText(event.target.value)
              setPage(1)
            }}
          />
        </div>
        <Select
          aria-label="Región"
          value={region}
          onChange={(event) => {
            setRegion(event.target.value as Region | '')
            setPage(1)
          }}
        >
          <option value="">Todas las regiones</option>
          {Object.entries(REGION_LABELS).map(([value, label]) => (
            <option key={value} value={value}>
              {label}
            </option>
          ))}
        </Select>
        <Select
          aria-label="Equipo"
          value={equipment}
          onChange={(event) => {
            setEquipment(event.target.value)
            setPage(1)
          }}
        >
          <option value="">Todo el equipo</option>
          {Object.entries(EQUIPMENT_LABELS).map(([value, label]) => (
            <option key={value} value={value}>
              {label}
            </option>
          ))}
        </Select>
      </div>
      <UiQueryBoundary isPending={query.isPending} error={query.error} onRetry={() => void query.refetch()}>
        {query.data && query.data.items.length === 0 ? (
          <EmptyState title="Sin resultados" description="Prueba con otra búsqueda o quita filtros." />
        ) : (
          <ul className={query.isPlaceholderData ? 'flex flex-col gap-2 opacity-60' : 'flex flex-col gap-2'}>
            {query.data?.items.map((exercise) => (
              <li key={exercise.id}>
                <Link href={`/ejercicios/${exercise.id}`} className="block focus-visible:outline-2 focus-visible:outline-accent">
                  <Card className="transition hover:bg-surface-2">
                    <UiExerciseCard exercise={exercise} />
                  </Card>
                </Link>
              </li>
            ))}
          </ul>
        )}
        {query.data ? (
          <UiPagination page={page} pageSize={EXERCISES_PAGE_SIZE} total={query.data.total} onPageChange={setPage} />
        ) : null}
      </UiQueryBoundary>
    </>
  )
}
