import { useState, useEffect, useRef } from 'react'
import Home from './components/Home'
import PlayersScreen from './components/PlayersScreen'
import ModeScreen from './components/ModeScreen'
import DifficultyScreen from './components/DifficultyScreen'
import SetupScreen from './components/SetupScreen'
import QometBoard from './components/QometBoard'
import QuixoBoard from './components/QuixoBoard'
import { PALETTE } from './lib/games'

const DEFAULT = {
  game: 'qomet',
  mode: 'pvp',
  players: 2,
  difficulty: 'ai_hard',
  seats: [
    { type: 'human', name: 'Joueur 1' },
    { type: 'human', name: 'Joueur 2' },
  ],
  colors: { X: PALETTE.Bleu, O: PALETTE.Rouge },
}

// Restaure l'écran + la config depuis un refresh précédent (sinon accueil).
const PERSIST_KEY = 'qogito_state'
function loadPersisted() {
  try { return JSON.parse(localStorage.getItem(PERSIST_KEY)) } catch { return null }
}

export default function App() {
  const boot = loadPersisted()
  const [screen, setScreen] = useState(boot?.screen || 'home')
  const [cfg, setCfg] = useState(boot?.cfg || DEFAULT)
  // Reprendre la partie backend uniquement si on a rechargé la page en pleine partie.
  const resumeRef = useRef(boot?.screen === 'play')

  const go = (next, patch = {}) => {
    setCfg(prev => ({ ...prev, ...patch }))
    setScreen(next)
  }
  const reset = () => { setCfg(DEFAULT); setScreen('home') }

  // Sauvegarde l'état à chaque changement (pour survivre à un refresh).
  useEffect(() => {
    try { localStorage.setItem(PERSIST_KEY, JSON.stringify({ screen, cfg })) } catch { /* ignore */ }
  }, [screen, cfg])

  // Le flag "resume" ne vaut que pour le tout premier rendu après refresh.
  useEffect(() => { resumeRef.current = false }, [])

  // Accueil = thème neutre ; sinon thème du jeu (chaud Qomet / froid Quixo)
  const theme = screen === 'home' ? undefined : cfg.game
  const resume = resumeRef.current

  return (
    <div className="app" data-game={theme}>
      {screen === 'home'       && <Home go={go} />}
      {screen === 'players'    && <PlayersScreen cfg={cfg} go={go} />}
      {screen === 'mode'       && <ModeScreen cfg={cfg} go={go} />}
      {screen === 'difficulty' && <DifficultyScreen cfg={cfg} go={go} />}
      {screen === 'setup'      && <SetupScreen cfg={cfg} go={go} />}
      {screen === 'play' && cfg.game === 'qomet' && <QometBoard cfg={cfg} go={go} reset={reset} resume={resume} />}
      {screen === 'play' && cfg.game === 'quixo' && <QuixoBoard cfg={cfg} go={go} reset={reset} resume={resume} />}
    </div>
  )
}
