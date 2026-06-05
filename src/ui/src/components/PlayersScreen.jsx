import { GAMES } from '../lib/games'
import { IconBack, IconDuo, IconGroup } from './icons'

// Choix du nombre de joueurs (Quixo) : 2 (duel) ou 4 (deux équipes).
export default function PlayersScreen({ cfg, go }) {
  const g = GAMES[cfg.game]
  const choose = (n) => go('mode', { players: n })

  return (
    <div className="screen">
      <div className="topbar">
        <button className="back-btn" onClick={() => go('home')}><IconBack /> Retour</button>
        <span className="crumbs"><b>{g.name}</b> · Joueurs</span>
      </div>

      <div className="screen__head fade-up">
        <span className="eyebrow">Nombre de joueurs</span>
        <h1 className="title">{g.name}</h1>
      </div>

      <div className="section-label fade-up d1">Combien êtes-vous ?</div>
      <div className="grid grid--2 fade-up d1">
        <div className="pick pick--center" onClick={() => choose(2)}>
          <div className="pick__emoji"><IconDuo size={34} /></div>
          <div className="pick__title">Deux joueurs</div>
          <p className="pick__desc">Duel en tête-à-tête.</p>
        </div>
        <div className="pick pick--center" onClick={() => choose(4)}>
          <div className="pick__emoji"><IconGroup size={34} /></div>
          <div className="pick__title">Quatre joueurs</div>
          <p className="pick__desc">Deux équipes de deux.</p>
        </div>
      </div>
    </div>
  )
}
