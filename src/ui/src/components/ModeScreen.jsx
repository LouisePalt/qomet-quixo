import { useEffect } from 'react'
import { GAMES } from '../lib/games'
import { IconBack } from './icons'

export default function ModeScreen({ cfg, go }) {
  const g = GAMES[cfg.game]
  const fourP = cfg.players === 4
  const choose = (mode) => go(mode === 'ia' ? 'difficulty' : 'setup', { mode })
  const back = () => go(g.maxPlayers === 4 ? 'players' : 'home')

  useEffect(() => {
    if (cfg.game === 'quixo' && cfg.players === 4) go('setup', { mode: 'custom' })
  }, [])

  return (
    <div className="screen">
      <div className="topbar">
        <button className="back-btn" onClick={back}><IconBack /> Retour</button>
        <span className="crumbs"><b>{g.name}</b>{fourP ? ' · 4 joueurs' : ''} · Mode</span>
      </div>

      <div className="screen__head fade-up">
        <span className="eyebrow">Mode de jeu</span>
        <h1 className="title">{g.name}</h1>
      </div>

      <div className="section-label fade-up d1">Comment voulez-vous jouer ?</div>
      <div className="grid grid--2 fade-up d1">
        <div className="pick pick--center" onClick={() => choose('pvp')}>
          <div className="pick__title">Joueur contre Joueur</div>
          <p className="pick__desc">{fourP ? 'Quatre joueurs, deux équipes.' : 'En local, à deux.'}</p>
        </div>
        <div className="pick pick--center" onClick={() => choose('ia')}>
          <div className="pick__title">Joueur contre IA</div>
          <p className="pick__desc">Affrontez l’ordinateur.</p>
        </div>
      </div>
    </div>
  )
}
