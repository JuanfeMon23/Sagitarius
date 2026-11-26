import { RoutineDetailView } from '@/features/routines'

export default async function RoutineDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params
  return <RoutineDetailView routineId={id} />
}
