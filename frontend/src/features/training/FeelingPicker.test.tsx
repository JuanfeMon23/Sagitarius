import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import { FeelingPicker } from './components/FeelingPicker'

describe('FeelingPicker', () => {
  it('ofrece las cinco sensaciones en orden del frío al cálido', () => {
    render(<FeelingPicker value={null} onChange={() => {}} />)

    const labels = screen.getAllByRole('button').map((button) => button.textContent)

    expect(labels).toEqual(['Muy débil', 'Débil', 'Normal', 'Pesado', 'Muy pesado'])
  })

  it('envía el valor de la API de la sensación elegida', async () => {
    const onChange = vi.fn()
    const user = userEvent.setup()
    render(<FeelingPicker value={null} onChange={onChange} />)

    await user.click(screen.getByRole('button', { name: 'Muy pesado' }))

    expect(onChange).toHaveBeenCalledWith('muy_pesado')
  })

  it('marca como activa solo la sensación seleccionada', () => {
    render(<FeelingPicker value="pesado" onChange={() => {}} />)

    expect(screen.getByRole('button', { name: 'Pesado' })).toHaveAttribute('aria-pressed', 'true')
    expect(screen.getByRole('button', { name: 'Normal' })).toHaveAttribute('aria-pressed', 'false')
  })

  it('se puede elegir con el teclado', async () => {
    const onChange = vi.fn()
    const user = userEvent.setup()
    render(<FeelingPicker value={null} onChange={onChange} />)

    await user.tab()
    await user.keyboard('{Enter}')
    await user.tab()
    await user.keyboard(' ')

    expect(onChange).toHaveBeenNthCalledWith(1, 'muy_debil')
    expect(onChange).toHaveBeenNthCalledWith(2, 'debil')
  })
})
