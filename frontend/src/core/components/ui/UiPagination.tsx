'use client'

import { Button } from 'virgo'

type UiPaginationProps = {
  page: number
  pageSize: number
  total: number
  onPageChange: (page: number) => void
}

export function UiPagination({ page, pageSize, total, onPageChange }: UiPaginationProps) {
  const pageCount = Math.max(1, Math.ceil(total / pageSize))
  if (pageCount <= 1) return null
  return (
    <nav aria-label="Paginación" className="flex items-center justify-between gap-3">
      <Button size="sm" variant="soft" disabled={page <= 1} onClick={() => onPageChange(page - 1)}>
        Anterior
      </Button>
      <span className="text-sm text-muted">
        Página {page} de {pageCount}
      </span>
      <Button size="sm" variant="soft" disabled={page >= pageCount} onClick={() => onPageChange(page + 1)}>
        Siguiente
      </Button>
    </nav>
  )
}
