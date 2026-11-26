import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import type { ExerciseSummary } from '@/core/types/api'
import { SetLogForm } from './components/SetLogForm'
import { buildValuesFromTemplate, workoutFormSchema } from './schemas/workoutLogSchema'
import type { DayTemplate } from './types/trainingTypes'

const squat: ExerciseSummary = {
  id: 'exercise-squat',
  name_es: 'Sentadilla con barra',
  name_en: 'Barbell Squat',
  region: 'lower',
  equipment: 'barbell',
  primary_muscles: ['quadriceps'],
  images: [],
}
const legPress: ExerciseSummary = { ...squat, id: 'exercise-press', name_es: 'Prensa de pierna', equipment: 'machine' }

const template: DayTemplate = {
  routine_day_id: 'day-1',
  day_name: 'Día de pierna',
  day_focus: 'lower',
  exercises: [
    {
      exercise: squat,
      position: 1,
      target_sets: 3,
      target_reps_min: 8,
      target_reps_max: 12,
      target_weight_kg: 60,
      rest_seconds: 90,
      notes: null,
      last: null,
    },
    {
      exercise: legPress,
      position: 2,
      target_sets: 2,
      target_reps_min: 10,
      target_reps_max: 15,
      target_weight_kg: null,
      rest_seconds: 120,
      notes: null,
      last: {
        session_id: 'session-0',
        started_at: '2026-11-20T18:00:00Z',
        sets: [
          { set_number: 1, reps: 10, weight_kg: 100, feeling: 'normal', comment: null },
          { set_number: 2, reps: 9, weight_kg: 102.5, feeling: 'pesado', comment: null },
        ],
      },
    },
  ],
}

const fixedNow = new Date(2026, 10, 26, 9, 15)

function renderForm(onSubmit = vi.fn()) {
  render(
    <SetLogForm
      focus="lower"
      initialValues={buildValuesFromTemplate(template, fixedNow)}
      submitLabel="Guardar entrenamiento"
      submitting={false}
      onSubmit={onSubmit}
    />,
  )
  return {
    onSubmit,
    squatSection: screen.getByRole('region', { name: 'Sentadilla con barra' }),
    pressSection: screen.getByRole('region', { name: 'Prensa de pierna' }),
  }
}

describe('SetLogForm: precarga', () => {
  it('crea tantas series como target_sets con reps máximas y peso objetivo', () => {
    const { squatSection } = renderForm()

    for (const setNumber of [1, 2, 3]) {
      expect(within(squatSection).getByLabelText(`Repeticiones serie ${setNumber}`)).toHaveValue('12')
      expect(within(squatSection).getByLabelText(`Peso serie ${setNumber}`)).toHaveValue('60.0')
    }
    expect(within(squatSection).queryByLabelText('Repeticiones serie 4')).not.toBeInTheDocument()
  })

  it('usa los valores de la última vez cuando existen y los muestra como referencia', () => {
    const { pressSection } = renderForm()

    expect(within(pressSection).getByLabelText('Repeticiones serie 1')).toHaveValue('10')
    expect(within(pressSection).getByLabelText('Peso serie 1')).toHaveValue('100.0')
    expect(within(pressSection).getByLabelText('Repeticiones serie 2')).toHaveValue('9')
    expect(within(pressSection).getByLabelText('Peso serie 2')).toHaveValue('102.5')
    expect(within(pressSection).getByText(/Última vez/)).toBeInTheDocument()
  })

  it('propone la fecha y hora actuales', () => {
    renderForm()

    expect(screen.getByLabelText('Fecha y hora')).toHaveValue('2026-11-26T09:15')
  })
})

describe('SetLogForm: validación', () => {
  it('no deja bajar las repeticiones de 1 ni el peso de 0', () => {
    const { squatSection } = renderForm()
    const repsInput = within(squatSection).getByLabelText('Repeticiones serie 1')
    const weightInput = within(squatSection).getByLabelText('Peso serie 1')

    fireEvent.change(repsInput, { target: { value: '0' } })
    fireEvent.blur(repsInput)
    fireEvent.change(weightInput, { target: { value: '-5' } })
    fireEvent.blur(weightInput)

    expect(repsInput).toHaveValue('1')
    expect(weightInput).toHaveValue('0.0')
    expect(within(squatSection).getByRole('button', { name: 'Disminuir Repeticiones serie 1' })).toBeDisabled()
    expect(within(squatSection).getByRole('button', { name: 'Disminuir Peso serie 1' })).toBeDisabled()
  })

  it('el esquema rechaza repeticiones menores que 1 y peso negativo', () => {
    const values = buildValuesFromTemplate(template, fixedNow)
    const [firstExercise, ...otherExercises] = values.exercises
    if (!firstExercise) throw new Error('fixture sin ejercicios')
    const invalidSet = { reps: 0, weight_kg: -1, feeling: 'normal' as const, comment: '' }

    const result = workoutFormSchema.safeParse({
      ...values,
      exercises: [{ ...firstExercise, sets: [invalidSet] }, ...otherExercises],
    })

    expect(result.success).toBe(false)
    const messages = result.error?.issues.map((issue) => issue.message)
    expect(messages).toContain('Mínimo 1 repetición')
    expect(messages).toContain('El peso no puede ser negativo')
  })

  it('exige elegir la sensación de cada serie antes de guardar', async () => {
    const user = userEvent.setup()
    const { onSubmit } = renderForm()

    await user.click(screen.getByRole('button', { name: 'Guardar entrenamiento' }))

    expect((await screen.findAllByText('Elige una sensación')).length).toBeGreaterThan(0)
    expect(onSubmit).not.toHaveBeenCalled()
  })

  it('rechaza una fecha futura', async () => {
    const user = userEvent.setup()
    const { onSubmit } = renderForm()

    fireEvent.change(screen.getByLabelText('Fecha y hora'), { target: { value: '2999-01-01T10:00' } })
    await user.click(screen.getByRole('button', { name: 'Guardar entrenamiento' }))

    expect(await screen.findByText('No puede ser una fecha futura')).toBeInTheDocument()
    expect(onSubmit).not.toHaveBeenCalled()
  })
})

describe('SetLogForm: envío', () => {
  it('envía el cuerpo con fecha con zona, sensaciones, comentario y objetivos editados', async () => {
    const user = userEvent.setup()
    const { onSubmit, squatSection, pressSection } = renderForm()

    fireEvent.change(screen.getByLabelText('Fecha y hora'), { target: { value: '2026-11-25T18:30' } })
    await user.click(within(squatSection).getByRole('button', { name: 'Aumentar Descanso' }))
    const squatFeelings = ['Normal', 'Pesado', 'Muy pesado']
    for (const [index, feeling] of squatFeelings.entries()) {
      await user.click(within(squatSection).getAllByRole('button', { name: feeling })[index] as HTMLElement)
    }
    await user.type(within(squatSection).getByLabelText('Comentario serie 3'), 'Casi fallo')
    await user.click(within(pressSection).getAllByRole('button', { name: 'Débil' })[0] as HTMLElement)
    await user.click(within(pressSection).getAllByRole('button', { name: 'Débil' })[1] as HTMLElement)
    await user.type(screen.getByLabelText('Notas de la sesión'), 'Buen día')
    await user.click(screen.getByRole('button', { name: 'Guardar entrenamiento' }))

    await waitFor(() => expect(onSubmit).toHaveBeenCalledTimes(1))
    const body = onSubmit.mock.calls[0]?.[0]
    expect(body.started_at).toBe(new Date('2026-11-25T18:30').toISOString())
    expect(body.notes).toBe('Buen día')
    expect(body.exercises).toHaveLength(2)
    expect(body.exercises[0]).toMatchObject({
      exercise_id: 'exercise-squat',
      position: 1,
      target_sets: 3,
      target_reps_min: 8,
      target_reps_max: 12,
      target_weight_kg: 60,
      rest_seconds: 105,
    })
    expect(body.exercises[0].sets).toEqual([
      { reps: 12, weight_kg: 60, feeling: 'normal', comment: null },
      { reps: 12, weight_kg: 60, feeling: 'pesado', comment: null },
      { reps: 12, weight_kg: 60, feeling: 'muy_pesado', comment: 'Casi fallo' },
    ])
    expect(body.exercises[1]).toMatchObject({ exercise_id: 'exercise-press', position: 2, target_weight_kg: null })
    expect(body.exercises[1].sets[1]).toEqual({ reps: 9, weight_kg: 102.5, feeling: 'debil', comment: null })
  })

  it('permite quitar un ejercicio y agregar o quitar series', async () => {
    const user = userEvent.setup()
    const { squatSection } = renderForm()

    await user.click(within(squatSection).getByRole('button', { name: 'Agregar serie' }))
    expect(within(squatSection).getByLabelText('Repeticiones serie 4')).toBeInTheDocument()
    await user.click(within(squatSection).getByRole('button', { name: 'Quitar serie 4' }))
    expect(within(squatSection).queryByLabelText('Repeticiones serie 4')).not.toBeInTheDocument()

    await user.click(within(squatSection).getByRole('button', { name: 'Quitar ejercicio Sentadilla con barra' }))
    expect(screen.queryByRole('region', { name: 'Sentadilla con barra' })).not.toBeInTheDocument()
  })
})
