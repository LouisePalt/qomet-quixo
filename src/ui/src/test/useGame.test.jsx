import { describe, it, expect, vi, beforeEach } from 'vitest'
import { renderHook, waitFor, act } from '@testing-library/react'
import { diffCells, useGameEngine } from '../lib/useGame'
import * as api from '../api'

vi.mock('../api', () => ({
  startGame: vi.fn(),
  playMove: vi.fn(),
  aiStep: vi.fn(),
  validMoves: vi.fn(),
}))

const board5 = () => Array.from({ length: 5 }, () => Array(5).fill('.'))

describe('diffCells', () => {
  it('deux boards identiques → Set vide', () => {
    const b = board5()
    expect(diffCells(b, b).size).toBe(0)
  })

  it('une case différente → Set avec la clé r,c correspondante', () => {
    const a = board5()
    const b = board5()
    b[2][3] = 'X'
    expect(diffCells(a, b)).toEqual(new Set(['2,3']))
  })

  it('a = null → Set vide', () => {
    expect(diffCells(null, board5()).size).toBe(0)
  })
})

describe('useGameEngine', () => {
  const seats2 = [
    { type: 'human', name: 'Alice' },
    { type: 'human', name: 'Bob' },
  ]
  const cfg = { game: 'quixo', seats: seats2 }
  const startResp = { board: board5(), player_turn: 0, status: 'running' }

  beforeEach(() => {
    vi.clearAllMocks()
    api.validMoves.mockResolvedValue([])
  })

  it('au montage, startGame est appelé avec les bons arguments', async () => {
    api.startGame.mockResolvedValue(startResp)
    const { result } = renderHook(() => useGameEngine(cfg))
    await waitFor(() => expect(result.current.status).toBe('running'))
    expect(api.startGame).toHaveBeenCalledWith(['human', 'human'], 'quixo')
  })

  it('si startGame résout, status === running et board est setté', async () => {
    api.startGame.mockResolvedValue(startResp)
    const { result } = renderHook(() => useGameEngine(cfg))
    await waitFor(() => expect(result.current.status).toBe('running'))
    expect(result.current.board).toEqual(startResp.board)
  })

  it('si startGame rejette, status === error et error contient un message', async () => {
    api.startGame.mockRejectedValue(new Error('network'))
    const { result } = renderHook(() => useGameEngine(cfg))
    await waitFor(() => expect(result.current.status).toBe('error'))
    expect(result.current.error).toBeTruthy()
  })

  it('humanMove ne fait rien si isHumanTurn est false (siège 0 = IA)', async () => {
    const aiCfg = {
      game: 'quixo',
      seats: [
        { type: 'ai_easy', name: 'IA' },
        { type: 'human', name: 'Bob' },
      ],
    }
    api.startGame.mockResolvedValue({ board: board5(), player_turn: 0, status: 'running' })
    // L'IA joue immédiatement; on la fait terminer en un coup non joué
    api.aiStep.mockResolvedValue({ played: false, player_turn: 0, status: 'running', winner: null })

    const { result } = renderHook(() => useGameEngine(aiCfg))
    await waitFor(() => expect(result.current.aiThinking).toBe(false))

    await act(async () => { result.current.onCell(0, 0) })

    expect(api.playMove).not.toHaveBeenCalled()
  })

  it('si playMove renvoie { valid: false }, error vaut "Coup invalide."', async () => {
    api.startGame.mockResolvedValue(startResp)
    // validMoves retourne un coup de dépôt en (2,2)
    api.validMoves.mockResolvedValue([
      { row_start: null, col_start: null, row_end: 2, col_end: 2 },
    ])
    api.playMove.mockResolvedValue({
      valid: false, board: null, player_turn: 0, status: 'running', winner: null,
    })

    const { result } = renderHook(() => useGameEngine(cfg))
    await waitFor(() => expect(result.current.status).toBe('running'))
    await waitFor(() => expect(result.current.placeable.has('2,2')).toBe(true))

    await act(async () => { result.current.onCell(2, 2) })

    await waitFor(() => expect(result.current.error).toBe('Coup invalide.'))
  })
})
