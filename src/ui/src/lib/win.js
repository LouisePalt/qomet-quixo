import { QOMET_CELLS } from './games'

const key = (r, c) => `${r},${c}`

// QOMET : trouve un carré (4 coins même couleur) de la couleur gagnante.
function qometWin(board, color) {
  const N = 7
  const ok = (r, c) => QOMET_CELLS.has(key(r, c))
  for (let s = 1; s < N; s++) {
    for (let r = 0; r < N; r++) {
      for (let c = 0; c < N; c++) {
        const corners = [[r, c], [r + s, c], [r, c + s], [r + s, c + s]]
        if (corners.every(([rr, cc]) => rr < N && cc < N && ok(rr, cc) && board[rr][cc] === color)) {
          return new Set(corners.map(([rr, cc]) => key(rr, cc)))
        }
      }
    }
  }
  return new Set()
}

// QUIXO : trouve la ligne / colonne / diagonale complète de la couleur gagnante.
function quixoWin(board, color) {
  const lines = []
  for (let r = 0; r < 5; r++) lines.push(Array.from({ length: 5 }, (_, c) => [r, c]))
  for (let c = 0; c < 5; c++) lines.push(Array.from({ length: 5 }, (_, r) => [r, c]))
  lines.push(Array.from({ length: 5 }, (_, i) => [i, i]))
  lines.push(Array.from({ length: 5 }, (_, i) => [i, 4 - i]))
  for (const line of lines) {
    if (line.every(([r, c]) => board[r][c] === color)) {
      return new Set(line.map(([r, c]) => key(r, c)))
    }
  }
  return new Set()
}

export function computeWinCells(game, board, color) {
  if (!board || !color) return new Set()
  return game === 'qomet' ? qometWin(board, color) : quixoWin(board, color)
}
