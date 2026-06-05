import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import Home from '../components/Home'

describe('Home', () => {
  it('rend les deux cartes QOMET et QUIXO', () => {
    render(<Home go={vi.fn()} />)
    expect(screen.getByText('QOMET')).toBeInTheDocument()
    expect(screen.getByText('QUIXO')).toBeInTheDocument()
  })

  it('cliquer sur la carte QOMET appelle go("mode", { game: "qomet" })', async () => {
    const go = vi.fn()
    render(<Home go={go} />)
    await userEvent.click(screen.getByTestId('game-card-qomet'))
    expect(go).toHaveBeenCalledWith('mode', expect.objectContaining({ game: 'qomet' }))
  })

  it('cliquer sur la carte QUIXO appelle go("players", { game: "quixo" })', async () => {
    const go = vi.fn()
    render(<Home go={go} />)
    await userEvent.click(screen.getByTestId('game-card-quixo'))
    expect(go).toHaveBeenCalledWith('players', expect.objectContaining({ game: 'quixo' }))
  })
})
