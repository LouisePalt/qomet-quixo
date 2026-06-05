import { useState } from 'react'
import { GAMES } from '../lib/games'
import { IconArrowRight } from './icons'
import RulesModal from './RulesModal'

function GameCard({ g, accent, accent2, letter, go, delay, onRules }) {
  const themed = {
    '--accent': accent,
    '--accent-2': accent2,
    '--accent-soft': accent + '22',
    '--accent-grad': `linear-gradient(135deg, ${accent}, ${accent2})`,
  }
  return (
    <div className={`pick fade-up ${delay}`} style={themed} data-testid={`game-card-${g.key}`}
      onClick={() => go(g.maxPlayers === 4 ? 'players' : 'mode', { game: g.key, players: 2 })}>
      <div className="row" style={{ justifyContent: 'space-between' }}>
        <div className="pick__icon" style={{ fontFamily: 'var(--font-title)', fontWeight: 700, fontSize: '1.4rem' }}>{letter}</div>
        <span style={{ color: accent }}><IconArrowRight /></span>
      </div>
      <div className="pick__title" style={{ color: accent }}>{g.name}</div>
      <p className="pick__desc">{g.tagline}</p>
      <button className="rules-link" onClick={(e) => { e.stopPropagation(); onRules(g.key) }}>
        Voir les règles
      </button>
    </div>
  )
}

export default function Home({ go }) {
  const [rules, setRules] = useState(null)
  return (
    <div className="screen">
      <div className="screen__head fade-up">
        <div className="logo">Qogito</div>
        <p className="tagline">Pensez chaque coup</p>
      </div>
      <div className="section-label fade-up d1">Choisissez votre jeu</div>
      <div className="grid grid--2 fade-up d1">
        <GameCard g={GAMES.qomet} accent="#f5c842" accent2="#e07b00" letter="Q" go={go} delay="d1" onRules={setRules} />
        <GameCard g={GAMES.quixo} accent="#b074ff" accent2="#7c3aed" letter="X" go={go} delay="d2" onRules={setRules} />
      </div>
      {rules && <RulesModal gameKey={rules} onClose={() => setRules(null)} />}
    </div>
  )
}
