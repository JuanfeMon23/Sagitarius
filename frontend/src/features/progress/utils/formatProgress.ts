const dateFormatter = new Intl.DateTimeFormat('es', { day: 'numeric', month: 'short' })
const longDateFormatter = new Intl.DateTimeFormat('es', { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric' })

export const formatShortDate = (isoDate: string): string => dateFormatter.format(new Date(isoDate))
export const formatLongDate = (isoDate: string): string => longDateFormatter.format(new Date(isoDate))

export function formatNumber(value: number): string {
  return Number.isInteger(value) ? String(value) : value.toFixed(1)
}
