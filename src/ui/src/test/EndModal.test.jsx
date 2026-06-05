import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import EndModal from '../components/EndModal'

const colorFor = (sym) => (sym === 'X' ? '#4a8ff5' : '#e0484f')
const seats2 = [{ name: 'Alice' }, { name: 'Bob' }]
const seats4 = [{ name: 'Alice' }, { name: 'Bob' }, { name: 'Charlie' }, { name: 'Dave' }]

describe('EndModal', () => {
  it('winner="X", seats[0]="Alice" → affiche le nom du gagnant "Alice"', () => {
    render(<EndModal cfg={{ game: 'quixo', players: 2, seats: seats2 }} winner="X" colorFor={colorFor} onReplay={vi.fn()} onMenu={vi.fn()} />)
    expect(screen.getByText('Alice')).toBeInTheDocument()
  })

  it('winner=null → affiche "Match nul"', () => {
    render(<EndModal cfg={{ game: 'quixo', players: 2, seats: seats2 }} winner={null} colorFor={colorFor} onReplay={vi.fn()} onMenu={vi.fn()} />)
    expect(screen.getByText('Match nul')).toBeInTheDocument()
  })

  it('pour Qomet avec winner → mentionne le carré parfait', () => {
    render(<EndModal cfg={{ game: 'qomet', players: 2, seats: seats2 }} winner="X" colorFor={colorFor} onReplay={vi.fn()} onMenu={vi.fn()} />)
    expect(screen.getByText(/Carré parfait formé/)).toBeInTheDocument()
  })

  it('pour Quixo avec winner → mentionne les cinq pions alignés', () => {
    render(<EndModal cfg={{ game: 'quixo', players: 2, seats: seats2 }} winner="X" colorFor={colorFor} onReplay={vi.fn()} onMenu={vi.fn()} />)
    expect(screen.getByText(/Cinq pions alignés/)).toBeInTheDocument()
  })

  it('cliquer "Rejouer" appelle onReplay', async () => {
    const onReplay = vi.fn()
    render(<EndModal cfg={{ game: 'quixo', players: 2, seats: seats2 }} winner="X" colorFor={colorFor} onReplay={onReplay} onMenu={vi.fn()} />)
    await userEvent.click(screen.getByRole('button', { name: /rejouer/i }))
    expect(onReplay).toHaveBeenCalled()
  })

  it('cliquer "Menu" appelle onMenu', async () => {
    const onMenu = vi.fn()
    render(<EndModal cfg={{ game: 'quixo', players: 2, seats: seats2 }} winner="X" colorFor={colorFor} onReplay={vi.fn()} onMenu={onMenu} />)
    await userEvent.click(screen.getByRole('button', { name: /menu/i }))
    expect(onMenu).toHaveBeenCalled()
  })

  it('en mode 4 joueurs, affiche "Équipe X" et non le nom du siège', () => {
    render(<EndModal cfg={{ game: 'quixo', players: 4, seats: seats4 }} winner="X" colorFor={colorFor} onReplay={vi.fn()} onMenu={vi.fn()} />)
    expect(screen.getByText('Équipe X')).toBeInTheDocument()
    expect(screen.queryByText('Alice')).not.toBeInTheDocument()
  })
})
