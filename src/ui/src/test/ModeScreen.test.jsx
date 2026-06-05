import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import ModeScreen from '../components/ModeScreen'

const cfgQomet = { game: 'qomet', players: 2 }
const cfgQuixo = { game: 'quixo', players: 2 }

describe('ModeScreen', () => {
  it('pour Qomet (maxPlayers: 2) : pas de sélecteur 2/4 joueurs', () => {
    render(<ModeScreen cfg={cfgQomet} go={vi.fn()} />)
    expect(screen.queryByText('2 joueurs')).not.toBeInTheDocument()
    expect(screen.queryByText(/4 joueurs/)).not.toBeInTheDocument()
  })

  it('le sélecteur 2/4 joueurs n\'est plus sur ModeScreen (déplacé sur la page Joueurs)', () => {
    render(<ModeScreen cfg={cfgQuixo} go={vi.fn()} />)
    expect(screen.queryByText('2 joueurs')).not.toBeInTheDocument()
    expect(screen.queryByText(/^4 joueurs/)).not.toBeInTheDocument()
  })

  it('cliquer "Joueur contre Joueur" appelle go("setup", ...)', async () => {
    const go = vi.fn()
    render(<ModeScreen cfg={cfgQomet} go={go} />)
    await userEvent.click(screen.getByText('Joueur contre Joueur'))
    expect(go).toHaveBeenCalledWith('setup', expect.objectContaining({ mode: 'pvp' }))
  })

  it('cliquer "Joueur contre IA" appelle go("difficulty", ...)', async () => {
    const go = vi.fn()
    render(<ModeScreen cfg={cfgQomet} go={go} />)
    await userEvent.click(screen.getByText('Joueur contre IA'))
    expect(go).toHaveBeenCalledWith('difficulty', expect.anything())
  })

  it('le bouton Retour appelle go("home")', async () => {
    const go = vi.fn()
    render(<ModeScreen cfg={cfgQomet} go={go} />)
    await userEvent.click(screen.getByRole('button', { name: /retour/i }))
    expect(go).toHaveBeenCalledWith('home')
  })
})
