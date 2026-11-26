'use client'

import { Card, EmptyState, PageHeader } from 'virgo'
import { UiQueryBoundary } from '@/core/components/ui/UiQueryBoundary'
import type { Feeling } from '@/core/types/api'
import { FEELING_ORDER } from '@/core/types/labels'
import { useExerciseProgress } from '../hooks/useProgress'
import type { ExerciseSessionPoint } from '../types/progressTypes'
import { formatShortDate } from '../utils/formatProgress'
import { FeelingDistribution } from './FeelingDistribution'
import { ProgressLineChart } from './ProgressLineChart'

function sumFeelings(sessions: readonly ExerciseSessionPoint[]): Partial<Record<Feeling, number>> {
  const totals: Partial<Record<Feeling, number>> = {}
  for (const session of sessions) {
    for (const feeling of FEELING_ORDER) {
      totals[feeling] = (totals[feeling] ?? 0) + (session.feelings[feeling] ?? 0)
    }
  }
  return totals
}

export function ExerciseProgressView({ exerciseId }: { exerciseId: string }) {
  const query = useExerciseProgress(exerciseId)
  const sessions = query.data?.sessions ?? []

  const pointsFor = (pick: (session: ExerciseSessionPoint) => number) =>
    sessions.map((session) => ({ label: formatShortDate(session.started_at), value: pick(session) }))

  return (
    <>
      <PageHeader title={query.data?.exercise.name_es ?? 'Progreso del ejercicio'} subtitle="Evolución por sesión" backHref="/progreso" />
      <UiQueryBoundary isPending={query.isPending} error={query.error} onRetry={() => void query.refetch()}>
        {sessions.length === 0 ? (
          <EmptyState title="Sin datos todavía" description="Cuando registres series de este ejercicio verás su progreso aquí." />
        ) : (
          <div className="flex flex-col gap-4">
            <Card>
              <ProgressLineChart title="Peso máximo" unit="kg" points={pointsFor((session) => session.max_weight_kg)} />
            </Card>
            <Card>
              <ProgressLineChart title="1RM estimado" unit="kg" points={pointsFor((session) => session.estimated_one_rep_max_kg)} />
            </Card>
            <Card>
              <ProgressLineChart title="Volumen por sesión" unit="kg" points={pointsFor((session) => session.volume_kg)} />
            </Card>
            <Card>
              <FeelingDistribution counts={sumFeelings(sessions)} />
            </Card>
          </div>
        )}
      </UiQueryBoundary>
    </>
  )
}
