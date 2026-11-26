'use client'

import { ArrowDown, ArrowUp, Pencil, Plus, Trash2 } from 'lucide-react'
import { useState } from 'react'
import { Badge, Button, Card, ConfirmModal, EmptyState, PageHeader, useToast } from 'virgo'
import { UiExerciseCard } from '@/core/components/ui/UiExerciseCard'
import { UiQueryBoundary } from '@/core/components/ui/UiQueryBoundary'
import { DAY_FOCUS_LABELS } from '@/core/types/labels'
import { toUserMessage } from '@/core/utils/toUserMessage'
import {
  useAddDayExercise,
  useCreateDay,
  useDeleteDay,
  useRemoveDayExercise,
  useReorderDayExercises,
  useRoutine,
  useUpdateDayExercise,
} from '../hooks/useRoutines'
import type { DayExercise, RoutineDay } from '../types/routinesTypes'
import { AddDayExerciseModal, EditTargetsModal } from './RoutineDayExerciseModals'
import { DayFormModal } from './RoutineFormModals'

export function RoutineDetailView({ routineId }: { routineId: string }) {
  const query = useRoutine(routineId)
  const createDay = useCreateDay(routineId)
  const [creatingDay, setCreatingDay] = useState(false)
  const routine = query.data

  return (
    <>
      <PageHeader
        title={routine?.name ?? 'Rutina'}
        subtitle={routine?.description ?? undefined}
        backHref="/rutinas"
        actions={
          routine && !routine.is_archived ? (
            <Button size="sm" onClick={() => setCreatingDay(true)}>
              <Plus aria-hidden="true" size={16} /> Día
            </Button>
          ) : null
        }
      />
      <UiQueryBoundary isPending={query.isPending} error={query.error} onRetry={() => void query.refetch()}>
        {routine && routine.days.length === 0 ? (
          <EmptyState
            title="Sin días todavía"
            description="Agrega un día con su enfoque (por ejemplo, tren inferior) y luego sus ejercicios."
            action={<Button onClick={() => setCreatingDay(true)}>Agregar día</Button>}
          />
        ) : (
          <div className="flex flex-col gap-4">
            {routine?.days.map((day) => <RoutineDayCard key={day.id} routineId={routineId} day={day} />)}
          </div>
        )}
      </UiQueryBoundary>
      <DayFormModal open={creatingDay} onClose={() => setCreatingDay(false)} onSubmit={(values) => createDay.mutateAsync(values)} />
    </>
  )
}

function formatTargets(dayExercise: DayExercise): string {
  const reps =
    dayExercise.target_reps_min === dayExercise.target_reps_max
      ? `${dayExercise.target_reps_min}`
      : `${dayExercise.target_reps_min}-${dayExercise.target_reps_max}`
  const weight = dayExercise.target_weight_kg ? ` · ${dayExercise.target_weight_kg} kg` : ''
  return `${dayExercise.target_sets} × ${reps}${weight} · descanso ${dayExercise.rest_seconds} s`
}

function RoutineDayCard({ routineId, day }: { routineId: string; day: RoutineDay }) {
  const toast = useToast()
  const [adding, setAdding] = useState(false)
  const [editing, setEditing] = useState<DayExercise | null>(null)
  const [confirmingDelete, setConfirmingDelete] = useState(false)
  const addExercise = useAddDayExercise(routineId, day.id)
  const updateExercise = useUpdateDayExercise(routineId, day.id)
  const removeExercise = useRemoveDayExercise(routineId, day.id)
  const reorderExercises = useReorderDayExercises(routineId, day.id)
  const deleteDay = useDeleteDay(routineId)

  const moveExercise = (index: number, direction: -1 | 1) => {
    const ids = day.exercises.map((dayExercise) => dayExercise.id)
    const target = index + direction
    const moved = ids[index]
    const swapped = ids[target]
    if (moved === undefined || swapped === undefined) return
    ids[index] = swapped
    ids[target] = moved
    reorderExercises.mutate(ids, { onError: (error) => toast.error(toUserMessage(error)) })
  }

  return (
    <Card className="flex flex-col gap-3">
      <div className="flex items-center justify-between gap-2">
        <div className="min-w-0">
          <h2 className="truncate text-lg font-semibold">{day.name}</h2>
          <Badge tone="accent">{DAY_FOCUS_LABELS[day.focus]}</Badge>
        </div>
        <Button variant="icon" aria-label={`Eliminar día ${day.name}`} onClick={() => setConfirmingDelete(true)}>
          <Trash2 size={18} />
        </Button>
      </div>

      {day.exercises.length === 0 ? (
        <p className="text-sm text-muted">Este día aún no tiene ejercicios.</p>
      ) : (
        <ul className="flex flex-col gap-3">
          {day.exercises.map((dayExercise, index) => (
            <li key={dayExercise.id} className="rounded-control bg-surface-2 p-3">
              <UiExerciseCard exercise={dayExercise.exercise} />
              <p className="mt-2 text-sm text-text-2">{formatTargets(dayExercise)}</p>
              <div className="mt-2 flex flex-wrap gap-2">
                <Button
                  variant="icon"
                  size="sm"
                  aria-label={`Subir ${dayExercise.exercise.name_es}`}
                  disabled={index === 0}
                  onClick={() => moveExercise(index, -1)}
                >
                  <ArrowUp size={16} />
                </Button>
                <Button
                  variant="icon"
                  size="sm"
                  aria-label={`Bajar ${dayExercise.exercise.name_es}`}
                  disabled={index === day.exercises.length - 1}
                  onClick={() => moveExercise(index, 1)}
                >
                  <ArrowDown size={16} />
                </Button>
                <Button variant="soft" size="sm" onClick={() => setEditing(dayExercise)}>
                  <Pencil aria-hidden="true" size={14} /> Objetivos
                </Button>
                <Button
                  variant="danger"
                  size="sm"
                  onClick={() =>
                    removeExercise.mutate(dayExercise.id, { onError: (error) => toast.error(toUserMessage(error)) })
                  }
                >
                  Quitar
                </Button>
              </div>
            </li>
          ))}
        </ul>
      )}

      <Button variant="dashed" onClick={() => setAdding(true)}>
        <Plus aria-hidden="true" size={16} /> Agregar ejercicio
      </Button>

      <AddDayExerciseModal
        open={adding}
        focus={day.focus}
        onClose={() => setAdding(false)}
        onAdd={(exercise, targets) => addExercise.mutateAsync({ exercise_id: exercise.id, ...targets })}
      />
      {editing ? (
        <EditTargetsModal
          open
          exerciseName={editing.exercise.name_es}
          initialTargets={{
            target_sets: editing.target_sets,
            target_reps_min: editing.target_reps_min,
            target_reps_max: editing.target_reps_max,
            target_weight_kg: editing.target_weight_kg ?? 0,
            rest_seconds: editing.rest_seconds,
          }}
          onClose={() => setEditing(null)}
          onSave={(targets) => updateExercise.mutateAsync({ dayExerciseId: editing.id, payload: targets })}
        />
      ) : null}
      <ConfirmModal
        open={confirmingDelete}
        onClose={() => setConfirmingDelete(false)}
        title="Eliminar día"
        message={`Se eliminará «${day.name}» con sus ejercicios. Las sesiones ya registradas se conservan.`}
        confirmLabel="Eliminar"
        tone="danger"
        loading={deleteDay.isPending}
        onConfirm={() =>
          deleteDay.mutate(day.id, {
            onSuccess: () => setConfirmingDelete(false),
            onError: (error) => toast.error(toUserMessage(error)),
          })
        }
      />
    </Card>
  )
}
