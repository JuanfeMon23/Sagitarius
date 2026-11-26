import type { Tone } from 'virgo'
import type { DayFocus, Feeling, Region } from './api'

export const REGION_LABELS: Record<Region, string> = {
  upper: 'Tren superior',
  lower: 'Tren inferior',
  core: 'Core',
  full_body: 'Cuerpo completo',
  cardio: 'Cardio',
}

export const DAY_FOCUS_LABELS: Record<DayFocus, string> = {
  upper: 'Tren superior',
  lower: 'Tren inferior',
  core: 'Core',
  cardio: 'Cardio',
  full_body: 'Cuerpo completo',
}

export const FEELING_ORDER: readonly Feeling[] = ['muy_debil', 'debil', 'normal', 'pesado', 'muy_pesado']

export const FEELING_LABELS: Record<Feeling, string> = {
  muy_debil: 'Muy débil',
  debil: 'Débil',
  normal: 'Normal',
  pesado: 'Pesado',
  muy_pesado: 'Muy pesado',
}

/** Del frío al cálido: azul, verde, neutro, ámbar, rojo. */
export const FEELING_TONES: Record<Feeling, Tone> = {
  muy_debil: 'info',
  debil: 'pos',
  normal: 'neutral',
  pesado: 'accent',
  muy_pesado: 'neg',
}

export const EQUIPMENT_LABELS: Record<string, string> = {
  'body only': 'Peso corporal',
  barbell: 'Barra',
  dumbbell: 'Mancuernas',
  machine: 'Máquina',
  cable: 'Polea',
  kettlebells: 'Pesa rusa',
  bands: 'Bandas',
  'e-z curl bar': 'Barra Z',
  'medicine ball': 'Balón medicinal',
  'exercise ball': 'Balón de ejercicio',
  'foam roll': 'Rodillo',
  other: 'Otro',
}

export function formatEquipment(equipment: string | null): string {
  if (!equipment) return 'Sin equipo'
  return EQUIPMENT_LABELS[equipment] ?? equipment
}
