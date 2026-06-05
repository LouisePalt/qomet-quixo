import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import SetupScreen from '../components/SetupScreen'

const pvpCfg = { game: 'qomet', mode: 'pvp', players: 2 }
const iaCfg  = { game: 'qomet', mode: 'ia',  players: 2, difficulty: 'ai_easy' }

describe('SetupScreen', () => {
  it('le champ nom du joueur 1 est pré-rempli avec "Joueur 1"', () => {
    render(<SetupScreen cfg={pvpCfg} go={vi.fn()} />)
    expect(screen.getAllByRole('textbox')[0]).toHaveValue('Joueur 1')
  })

  it('changer le nom met à jour le champ', async () => {
    render(<SetupScreen cfg={pvpCfg} go={vi.fn()} />)
    const input = screen.getAllByRole('textbox')[0]
    await userEvent.clear(input)
    await userEvent.type(input, 'Alice')
    expect(input).toHaveValue('Alice')
  })

  it('en mode IA, le siège 2 affiche un label IA (non éditable)', () => {
    render(<SetupScreen cfg={iaCfg} go={vi.fn()} />)
    // Le label IA est visible
    expect(screen.getByText(/IA · Facile/)).toBeInTheDocument()
    // Un seul input : le siège IA n'est pas éditable
    expect(screen.getAllByRole('textbox')).toHaveLength(1)
  })

  it('cliquer "Commencer la partie" appelle go("play", ...)', async () => {
    const go = vi.fn()
    render(<SetupScreen cfg={pvpCfg} go={go} />)
    await userEvent.click(screen.getByRole('button', { name: /commencer/i }))
    expect(go).toHaveBeenCalledWith('play', expect.anything())
  })

  it('un swatch de la couleur prise par l\'autre équipe a la classe is-taken', () => {
    const { container } = render(<SetupScreen cfg={pvpCfg} go={vi.fn()} />)
    // Initialement X=Bleu, O=Rouge → dans chaque groupe l'autre couleur est verrouillée
    const taken = container.querySelectorAll('.swatch-btn.is-taken')
    expect(taken.length).toBeGreaterThan(0)
  })
})
