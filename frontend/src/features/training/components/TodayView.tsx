import { Dumbbell } from 'lucide-react'
import { Button, Card, PageHeader } from 'virgo'

export function TodayView() {
  return (
    <>
      <PageHeader title="Hoy" subtitle="Registra lo que entrenaste" />
      <Card className="flex flex-col items-center gap-4 py-8 text-center">
        <span aria-hidden="true" className="inline-flex rounded-full bg-accent-soft p-4 text-accent">
          <Dumbbell size={32} />
        </span>
        <p className="text-text-2">Elige la rutina y el día que entrenaste.</p>
        <Button href="/registrar" size="lg">
          Registrar entrenamiento
        </Button>
      </Card>
    </>
  )
}
