// Client API du backend FastAPI (axios).
import axios from 'axios'

export const API_URL = import.meta.env.VITE_API_BASE
const http = axios.create({ baseURL: API_URL })

let _firstPlayer = 0
export function setFirstPlayer(n) { _firstPlayer = n }

// Démarre une partie. players = liste de types ["human","ai_easy",...] (2 ou 4).
export async function startGame(players, game) {
  const body = {
    player1_type: players[0],
    player2_type: players[1],
    game,
    first_player: _firstPlayer,
  }
  if (players[2] && players[3]) {
    body.player3_type = players[2]
    body.player4_type = players[3]
  }
  const { data } = await http.post('/start', body)
  return data
}

// Joue un coup humain. playAi=false => l'IA ne joue pas (on l'animera via aiStep).
export async function playMove({ rowStart = null, colStart = null, rowEnd, colEnd, dotTo = null, playAi = true }) {
  const { data } = await http.post('/move', {
    row_start: rowStart, col_start: colStart, row_end: rowEnd, col_end: colEnd,
    dot_to: dotTo, play_ai: playAi,
  })
  return data
}

// Joue UN coup d'IA (pour animer).
export async function aiStep() {
  const { data } = await http.post('/ai_step')
  return data
}

// Coups valides du joueur courant.
export async function validMoves() {
  const { data } = await http.get('/valid_moves')
  return data
}

// Annule le dernier coup (humain ou IA).
export async function undoMove() {
  const { data } = await http.post('/undo')
  return data
}

// État complet de la partie en cours (pour reprendre après un refresh).
export async function getState() {
  const { data } = await http.get('/state')
  return data
}
