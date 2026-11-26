'use client'

import { Alert, Button, Spinner } from 'virgo'
import type { ReactNode } from 'react'
import { toUserMessage } from '../../utils/toUserMessage'

type UiQueryBoundaryProps = {
  isPending: boolean
  error: unknown
  onRetry?: () => void
  children: ReactNode
}

export function UiQueryBoundary({ isPending, error, onRetry, children }: UiQueryBoundaryProps) {
  if (isPending) {
    return (
      <div className="flex justify-center py-10">
        <Spinner />
      </div>
    )
  }
  if (error) {
    return (
      <Alert
        tone="neg"
        title="No se pudo cargar"
        action={onRetry ? <Button size="sm" variant="soft" onClick={onRetry}>Reintentar</Button> : undefined}
      >
        {toUserMessage(error)}
      </Alert>
    )
  }
  return <>{children}</>
}
