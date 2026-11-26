import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { jsonResponse, renderWithQueryClient } from '@/core/testing/renderWithProviders'
import type { ExerciseSummary } from '@/core/types/api'
import { ExercisePicker } from './components/ExercisePicker'

const squat: ExerciseSummary = {
  id: 'exercise-squat',
  name_es: 'Sentadilla con barra',
  name_en: 'Barbell Squat',
  region: 'lower',
  equipment: 'barbell',
  primary_muscles: ['quadriceps'],
  images: [],
}

function stubExercisesApi(items: ExerciseSummary[]) {
  const fetchMock = vi.fn<(url: string) => Promise<Response>>(async () =>
    jsonResponse({ items, total: items.length, page: 1, page_size: 20 }),
  )
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

function requestedUrls(fetchMock: ReturnType<typeof stubExercisesApi>): URL[] {
  return fetchMock.mock.calls.map((call) => new URL(call[0], 'http://localhost'))
}

describe('ExercisePicker', () => {
  afterEach(() => vi.unstubAllGlobals())

  it('pide a la API los ejercicios del enfoque del día y muestra solo lo devuelto', async () => {
    const fetchMock = stubExercisesApi([squat])

    renderWithQueryClient(<ExercisePicker focus="lower" onSelect={() => {}} />)

    expect(await screen.findByText('Sentadilla con barra')).toBeInTheDocument()
    expect(screen.queryByText('Press de banca')).not.toBeInTheDocument()
    expect(requestedUrls(fetchMock)[0]?.searchParams.get('focus')).toBe('lower')
  })

  it('muestra región y equipo de cada ejercicio', async () => {
    stubExercisesApi([squat])

    renderWithQueryClient(<ExercisePicker focus="lower" onSelect={() => {}} />)

    await screen.findByText('Sentadilla con barra')
    expect(screen.getByText('Tren inferior')).toBeInTheDocument()
    expect(screen.getByText('Barra')).toBeInTheDocument()
  })

  it('busca por texto enviando q junto con el enfoque', async () => {
    const fetchMock = stubExercisesApi([squat])
    const user = userEvent.setup()

    renderWithQueryClient(<ExercisePicker focus="lower" onSelect={() => {}} />)
    await user.type(await screen.findByRole('searchbox', { name: 'Buscar ejercicio' }), 'sent')

    await waitFor(() => {
      const lastUrl = requestedUrls(fetchMock).at(-1)
      expect(lastUrl?.searchParams.get('q')).toBe('sent')
      expect(lastUrl?.searchParams.get('focus')).toBe('lower')
    })
  })

  it('avisa qué ejercicio se eligió', async () => {
    stubExercisesApi([squat])
    const onSelect = vi.fn()
    const user = userEvent.setup()

    renderWithQueryClient(<ExercisePicker focus="lower" onSelect={onSelect} />)
    await user.click(await screen.findByRole('button', { name: /Sentadilla con barra/ }))

    expect(onSelect).toHaveBeenCalledWith(squat)
  })
})
