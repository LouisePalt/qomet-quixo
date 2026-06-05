import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import DifficultyScreen from '../components/DifficultyScreen'

const cfg = { game: 'qomet' }

describe('DifficultyScreen', () => {
  it('rend les 3 niveaux (Facile, Moyen, Difficile)', () => {
    render(<DifficultyScreen cfg={cfg} go={vi.fn()} />)
    expect(screen.getByText('Facile')).toBeInTheDocument()
    expect(screen.getByText('Moyen')).toBeInTheDocument()
    expect(screen.getByText('Difficile')).toBeInTheDocument()
  })

  it('cliquer sur Facile appelle go("setup", { difficulty: "ai_easy" })', async () => {
    const go = vi.fn()
    render(<DifficultyScreen cfg={cfg} go={go} />)
    await userEvent.click(screen.getByText('Facile'))
    expect(go).toHaveBeenCalledWith('setup', expect.objectContaining({ difficulty: 'ai_easy' }))
  })

  it('les niveaux sont épurés : pas de badge ni de description', () => {
    render(<DifficultyScreen cfg={cfg} go={vi.fn()} />)
    // refonte : on n'affiche plus que le nom du niveau (pas de tag "Détente"/"Expert")
    expect(screen.queryByText('Détente')).not.toBeInTheDocument()
    expect(screen.queryByText('Expert')).not.toBeInTheDocument()
  })

  it('le bouton Retour appelle go("mode")', async () => {
    const go = vi.fn()
    render(<DifficultyScreen cfg={cfg} go={go} />)
    await userEvent.click(screen.getByRole('button', { name: /retour/i }))
    expect(go).toHaveBeenCalledWith('mode')
  })
})
