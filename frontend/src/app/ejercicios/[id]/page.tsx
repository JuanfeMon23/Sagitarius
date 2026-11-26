import { ExerciseDetailView } from '@/features/exercises'

export default async function ExerciseDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params
  return <ExerciseDetailView exerciseId={id} />
}
