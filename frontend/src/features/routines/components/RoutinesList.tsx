'use client'

import { Archive, ArchiveRestore, Plus } from 'lucide-react'
import Link from 'next/link'
import { useState } from 'react'
import { Badge, Button, Card, EmptyState, PageHeader, Switch, useToast } from 'virgo'
import { UiQueryBoundary } from '@/core/components/ui/UiQueryBoundary'
import { toUserMessage } from '@/core/utils/toUserMessage'
import { useCreateRoutine, useRoutines, useUpdateRoutine } from '../hooks/useRoutines'
import { RoutineFormModal } from './RoutineFormModals'

export function RoutinesList() {
  const [showArchived, setShowArchived] = useState(false)
  const [creating, setCreating] = useState(false)
  const query = useRoutines(showArchived)
  const createRoutine = useCreateRoutine()
  const updateRoutine = useUpdateRoutine()
  const toast = useToast()

  const toggleArchived = (routineId: string, isArchived: boolean) =>
    updateRoutine.mutate(
      { routineId, payload: { is_archived: isArchived } },
      {
        onSuccess: () => toast.success(isArchived ? 'Rutina archivada' : 'Rutina restaurada'),
        onError: (error) => toast.error(toUserMessage(error)),
      },
    )

  return (
    <>
      <PageHeader
        title="Rutinas"
        subtitle="Tus planes de entrenamiento"
        actions={
          <Button size="sm" onClick={() => setCreating(true)}>
            <Plus aria-hidden="true" size={16} /> Nueva
          </Button>
        }
      />
      <Switch checked={showArchived} onChange={setShowArchived} label="Mostrar archivadas" />
      <UiQueryBoundary isPending={query.isPending} error={query.error} onRetry={() => void query.refetch()}>
        {query.data && query.data.length === 0 ? (
          <EmptyState
            title="Aún no tienes rutinas"
            description="Crea una rutina y agrégale días con ejercicios."
            action={<Button onClick={() => setCreating(true)}>Crear rutina</Button>}
          />
        ) : (
          <ul className="flex flex-col gap-3">
            {query.data?.map((routine) => (
              <li key={routine.id}>
                <Card className="flex items-center gap-3">
                  <Link href={`/rutinas/${routine.id}`} className="min-w-0 flex-1 focus-visible:outline-2 focus-visible:outline-accent">
                    <p className="truncate font-semibold">{routine.name}</p>
                    {routine.description ? <p className="truncate text-sm text-muted">{routine.description}</p> : null}
                    {routine.is_archived ? <Badge className="mt-1">Archivada</Badge> : null}
                  </Link>
                  <Button
                    variant="icon"
                    aria-label={routine.is_archived ? `Restaurar ${routine.name}` : `Archivar ${routine.name}`}
                    onClick={() => toggleArchived(routine.id, !routine.is_archived)}
                  >
                    {routine.is_archived ? <ArchiveRestore size={18} /> : <Archive size={18} />}
                  </Button>
                </Card>
              </li>
            ))}
          </ul>
        )}
      </UiQueryBoundary>
      <RoutineFormModal
        open={creating}
        onClose={() => setCreating(false)}
        onSubmit={(values) =>
          createRoutine.mutateAsync({ name: values.name, description: values.description || null })
        }
      />
    </>
  )
}
