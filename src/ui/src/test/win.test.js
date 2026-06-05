import { describe, it, expect } from 'vitest'
import { computeWinCells } from '../lib/win'

const quixoBoard = () => Array.from({ length: 5 }, () => Array(5).fill('.'))
const qometBoard = () => Array.from({ length: 7 }, () => Array(7).fill('.'))

describe('computeWinCells – Quixo', () => {
  it('détecte une ligne complète', () => {
    const board = quixoBoard()
    board[2] = ['X', 'X', 'X', 'X', 'X']
    expect(computeWinCells('quixo', board, 'X')).toEqual(
      new Set(['2,0', '2,1', '2,2', '2,3', '2,4'])
    )
  })

  it('détecte une colonne complète', () => {
    const board = quixoBoard()
    for (let r = 0; r < 5; r++) board[r][3] = 'O'
    expect(computeWinCells('quixo', board, 'O')).toEqual(
      new Set(['0,3', '1,3', '2,3', '3,3', '4,3'])
    )
  })

  it('détecte la diagonale principale', () => {
    const board = quixoBoard()
    for (let i = 0; i < 5; i++) board[i][i] = 'X'
    expect(computeWinCells('quixo', board, 'X')).toEqual(
      new Set(['0,0', '1,1', '2,2', '3,3', '4,4'])
    )
  })

  it('détecte la diagonale anti', () => {
    const board = quixoBoard()
    for (let i = 0; i < 5; i++) board[i][4 - i] = 'O'
    expect(computeWinCells('quixo', board, 'O')).toEqual(
      new Set(['0,4', '1,3', '2,2', '3,1', '4,0'])
    )
  })

  it('ligne incomplète → Set vide', () => {
    const board = quixoBoard()
    board[0] = ['X', 'X', 'X', 'X', '.']
    expect(computeWinCells('quixo', board, 'X').size).toBe(0)
  })
})

describe('computeWinCells – Qomet', () => {
  it('détecte un carré valide (taille 3 : coins 0,0 / 3,0 / 0,3 / 3,3)', () => {
    const board = qometBoard()
    // Ces 4 cases sont dans QOMET_CELLS
    board[0][0] = 'X'
    board[3][0] = 'X'
    board[0][3] = 'X'
    board[3][3] = 'X'
    const result = computeWinCells('qomet', board, 'X')
    expect(result).toEqual(new Set(['0,0', '3,0', '0,3', '3,3']))
  })

  it('pas de carré complet → Set vide', () => {
    const board = qometBoard()
    board[0][0] = 'X'
    board[3][0] = 'X'
    // seulement 2 coins sur 4
    expect(computeWinCells('qomet', board, 'X').size).toBe(0)
  })
})

describe('computeWinCells – cas limites', () => {
  it('board = null → Set vide', () => {
    expect(computeWinCells('quixo', null, 'X').size).toBe(0)
  })

  it('color = null → Set vide', () => {
    expect(computeWinCells('quixo', quixoBoard(), null).size).toBe(0)
  })
})
