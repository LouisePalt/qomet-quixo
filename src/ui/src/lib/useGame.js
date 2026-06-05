import { useState, useEffect, useCallback, useRef } from 'react'
import { startGame, playMove, aiStep, validMoves, undoMove, getState } from '../api'
import { computeWinCells } from './win'

const key = (r, c) => `${r},${c}`

export function diffCells(a, b) {
  const s = new Set()
  if (!a || !b) return s
  for (let r = 0; r < a.length; r++)
    for (let c = 0; c < a[r].length; c++)
      if (a[r][c] !== b[r][c]) s.add(key(r, c))
  return s
}

// Moteur de jeu partagé par QometBoard et QuixoBoard.
// L'IA est animée coup par coup via /ai_step (play_ai=false côté /move).
export function useGameEngine(cfg, resume = false) {
  const [board, setBoard] = useState(null)
  const [dots, setDots] = useState(null)   // Quixo 4 j. : grille des points d'orientation (siège ou null)
  const [turn, setTurn] = useState(0)
  const [status, setStatus] = useState('loading')
  const [winner, setWinner] = useState(null)
  const [error, setError] = useState(null)
  const [selected, setSelected] = useState(null) // {r,c}
  const [moves, setMoves] = useState([])          // coups valides du joueur courant (humain)
  const [changed, setChanged] = useState(new Set()) // cases à faire clignoter (dernier coup)
  const [aiThinking, setAiThinking] = useState(false)
  const [orientTeammate, setOrientTeammate] = useState(false) // Quixo 4 j. : orienter le point vers le coéquipier (sinon vers soi)
  const [lastMove, setLastMove] = useState(null) // dernier coup appliqué {r0,c0,r1,c1,id} — sert à animer le glissement de la rangée
  const [winCells, setWinCells] = useState(new Set())
  const [showEnd, setShowEnd] = useState(false)
  const busy = useRef(false)
  const moveId = useRef(0) // identifiant croissant de coup (force le rejeu de l'animation)

  const seats = cfg.seats
  const types = seats.map(s => s.type)
  const isHumanTurn = status === 'running' && seats[turn] && seats[turn].type === 'human'
  const fourP = cfg.game === 'quixo' && seats.length === 4

  const restart = useCallback(async () => {
    setStatus('loading'); setError(null); setSelected(null)
    setWinner(null); setMoves([]); setChanged(new Set()); setAiThinking(false)
    setWinCells(new Set()); setShowEnd(false); setOrientTeammate(false); setLastMove(null)
    try {
      const d = await startGame(types, cfg.game)
      setBoard(d.board); setDots(d.dots); setTurn(d.player_turn); setStatus(d.status)
      // si le tout premier joueur est une IA (rare), on la lance
      if (d.status === 'running' && seats[d.player_turn] && seats[d.player_turn].type !== 'human') {
        runAi(d.board)
      }
    } catch {
      setError('Serveur injoignable. Lance le backend : uvicorn app:app --port 8000')
      setStatus('error')
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [cfg.game])

  // Récupère les coups valides dès que c'est au tour d'un humain.
  useEffect(() => {
    let alive = true
    if (isHumanTurn) {
      validMoves().then(m => alive && setMoves(m)).catch(() => {})
    } else {
      setMoves([])
    }
    return () => { alive = false }
  }, [isHumanTurn, turn, board])

  // Quand il y a un gagnant : on surligne les cases gagnantes, PUIS on ouvre la modale.
  useEffect(() => {
    if (winner && board) {
      setWinCells(computeWinCells(cfg.game, board, winner))
      const t = setTimeout(() => setShowEnd(true), 1300)
      return () => clearTimeout(t)
    }
  }, [winner, board, cfg.game])

  // Déroule les coups d'IA un par un, avec une pause pour l'animation.
  const runAi = useCallback(async (fromBoard) => {
    let prev = fromBoard
    setAiThinking(true)
    while (true) {
      let res
      try { res = await aiStep() } catch { break }
      if (!res.played) {
        setTurn(res.player_turn); setStatus(res.status)
        if (res.winner) setWinner(res.winner)
        break
      }
      const flashed = diffCells(prev, res.board)
      prev = res.board
      moveId.current += 1
      setLastMove({ r0: res.move.row_start, c0: res.move.col_start, r1: res.move.row_end, c1: res.move.col_end, id: moveId.current })
      setBoard(res.board); setDots(res.dots); setTurn(res.player_turn); setStatus(res.status); setChanged(flashed)
      if (res.winner) setWinner(res.winner)
      await new Promise(r => setTimeout(r, 680))
      setChanged(new Set())
      if (res.status !== 'running') break
    }
    setAiThinking(false)
  }, [])

  // Reprend la partie en cours côté backend (après un refresh) au lieu d'en relancer une.
  const resumeGame = useCallback(async () => {
    setStatus('loading'); setError(null)
    try {
      const d = await getState()
      setBoard(d.board); setDots(d.dots); setTurn(d.player_turn); setStatus(d.status)
      if (d.winner) setWinner(d.winner)
      if (d.status === 'running' && seats[d.player_turn] && seats[d.player_turn].type !== 'human') {
        runAi(d.board)
      }
    } catch {
      setError('Serveur injoignable. Lance le backend : uvicorn app:app --port 8000')
      setStatus('error')
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [runAi])

  // Au montage : reprendre (refresh) si demandé, sinon lancer une nouvelle partie.
  const booted = useRef(resume)
  useEffect(() => {
    if (booted.current) { booted.current = false; resumeGame() }
    else { restart() }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [restart])

  const humanMove = useCallback(async (mv) => {
    if (busy.current || !isHumanTurn) return
    busy.current = true
    setError(null)
    const prev = board
    // Quixo 4 j. : oriente le point vers soi (siège courant) ou vers le coéquipier.
    const dotTo = fourP ? (orientTeammate ? (turn + 2) % 4 : turn) : null
    try {
      const d = await playMove({ ...mv, dotTo, playAi: false })
      if (!d.valid) { setError('Coup invalide.'); setSelected(null); busy.current = false; return }
      const flashed = diffCells(prev, d.board)
      moveId.current += 1
      setLastMove({ r0: mv.rowStart, c0: mv.colStart, r1: mv.rowEnd, c1: mv.colEnd, id: moveId.current })
      setBoard(d.board); setDots(d.dots); setTurn(d.player_turn); setStatus(d.status); setSelected(null)
      setOrientTeammate(false)  // par défaut « vers moi » au prochain coup
      if (d.winner) setWinner(d.winner)
      setChanged(flashed); setTimeout(() => setChanged(new Set()), 700)
      if (d.status === 'running' && seats[d.player_turn] && seats[d.player_turn].type !== 'human') {
        await runAi(d.board)
      }
    } catch {
      setError('Erreur réseau.')
    }
    busy.current = false
  }, [board, seats, isHumanTurn, runAi, fourP, orientTeammate, turn])

  const selectPiece = useCallback((r, c) => {
    if (!isHumanTurn) return
    if (selected && selected.r === r && selected.c === c) { setSelected(null); return }
    const has = moves.some(m => m.row_start === r && m.col_start === c)
    if (!has) { setError("Ce pion n'a aucun déplacement possible."); return }
    setError(null); setSelected({ r, c })
  }, [isHumanTurn, selected, moves])

  // Ensembles dérivés pour l'affichage des états de cases.
  const destSet = new Set(
    selected ? moves.filter(m => m.row_start === selected.r && m.col_start === selected.c)
                     .map(m => key(m.row_end, m.col_end)) : []
  )
  const placeable = new Set(moves.filter(m => m.row_start === null).map(m => key(m.row_end, m.col_end)))
  const sources = new Set(moves.filter(m => m.row_start !== null).map(m => key(m.row_start, m.col_start)))

  // Clic générique : destination > sélection d'une pièce > dépôt > désélection.
  const onCell = useCallback((r, c) => {
    if (!isHumanTurn) return
    const k = key(r, c)
    if (selected && destSet.has(k)) {
      humanMove({ rowStart: selected.r, colStart: selected.c, rowEnd: r, colEnd: c })
    } else if (sources.has(k)) {
      selectPiece(r, c)
    } else if (placeable.has(k) && !selected) {
      humanMove({ rowStart: null, colStart: null, rowEnd: r, colEnd: c })
    } else {
      setSelected(null)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isHumanTurn, selected, humanMove, selectPiece])

  // Annule le dernier coup (humain ou IA) et restaure l'état précédent.
  const undo = useCallback(async () => {
    if (busy.current || aiThinking) return
    busy.current = true
    setError(null)
    const prev = board
    try {
      const d = await undoMove()
      if (!d.valid) { busy.current = false; return }
      const flashed = diffCells(prev, d.board)
      setBoard(d.board); setDots(d.dots); setTurn(d.player_turn); setStatus(d.status)
      setWinner(null); setWinCells(new Set()); setShowEnd(false)
      setSelected(null); setLastMove(null)  // pas d'animation de glissement sur une annulation
      setChanged(flashed); setTimeout(() => setChanged(new Set()), 700)
    } catch { setError('Erreur réseau.') }
    busy.current = false
  }, [board, aiThinking])

  return {
    board, dots, turn, status, winner, error, selected, aiThinking, changed,
    isHumanTurn, seats, winCells, showEnd, fourP, orientTeammate, setOrientTeammate, lastMove,
    destSet, placeable, sources,
    canUndo: !aiThinking && status === 'running',
    restart, onCell, setError, undo,
  }
}
