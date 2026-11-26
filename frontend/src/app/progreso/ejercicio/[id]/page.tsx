import { ExerciseProgressView } from '@/features/progress'

export default async function ExerciseProgressPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params
  return <ExerciseProgressView exerciseId={id} />
}
