'use client'

import Link from 'next/link'
import { useState } from 'react'
import { Badge, Card, EmptyState, PageHeader } from 'virgo'
import { UiPagination } from '@/core/components/ui/UiPagination'
import { UiQueryBoundary } from '@/core/components/ui/UiQueryBoundary'
import { DAY_FOCUS_LABELS } from '@/core/types/labels'
import { HISTORY_PAGE_SIZE } from '../api/progressApi'
import { useSessionHistory } from '../hooks/useProgress'
import { formatLongDate, formatNumber } from '../utils/formatProgress'

export function SessionHistory() {
  const [page, setPage] = useState(1)
  const query = useSessionHistory(page)

  return (
    <>
      <PageHeader title="Progreso" subtitle="Historial de entrenamientos" />
      <p className="text-sm text-muted">
        Para ver las gráficas de un ejercicio, ábrelo desde el catálogo de Ejercicios y pulsa «Ver progreso».
      </p>
      <UiQueryBoundary isPending={query.isPending} error={query.error} onRetry={() => void query.refetch()}>
        {query.data && query.data.items.length === 0 ? (
          <EmptyState title="Sin entrenamientos" description="Tus sesiones registradas aparecerán aquí." />
        ) : (
          <ul className={query.isPlaceholderData ? 'flex flex-col gap-3 opacity-60' : 'flex flex-col gap-3'}>
            {query.data?.items.map((session) => (
              <li key={session.id}>
                <Link href={`/progreso/sesion/${session.id}`} className="block focus-visible:outline-2 focus-visible:outline-accent">
                <Card className="transition hover:bg-surface-2">
                  <div className="flex items-start justify-between gap-2">
                    <div className="min-w-0">
                      <p className="truncate font-semibold">{session.day_name}</p>
                      <p className="text-sm text-muted">{formatLongDate(session.started_at)}</p>
                    </div>
                    <Badge tone={session.status === 'finished' ? 'pos' : 'accent'}>
                      {session.status === 'finished' ? 'Terminada' : 'En curso'}
                    </Badge>
                  </div>
                  <div className="mt-2 flex flex-wrap gap-2">
                    <Badge tone="accent">{DAY_FOCUS_LABELS[session.day_focus]}</Badge>
                    <Badge>{session.exercise_count} ejercicios</Badge>
                    <Badge>{session.set_count} series</Badge>
                    <Badge>{formatNumber(session.total_volume_kg)} kg de volumen</Badge>
                  </div>
                </Card>
                </Link>
              </li>
            ))}
          </ul>
        )}
        {query.data ? (
          <UiPagination page={page} pageSize={HISTORY_PAGE_SIZE} total={query.data.total} onPageChange={setPage} />
        ) : null}
      </UiQueryBoundary>
    </>
  )
}
