import { GAMES, DIFFICULTIES } from '../lib/games'
import { IconBack } from './icons'

export default function DifficultyScreen({ cfg, go }) {
  const g = GAMES[cfg.game]
  return (
    <div className="screen">
      <div className="topbar">
        <button className="back-btn" onClick={() => go('mode')}><IconBack /> Retour</button>
        <span className="crumbs"><b>{g.name}</b> · IA · Difficulté</span>
      </div>

      <div className="screen__head fade-up">
        <span className="eyebrow">Difficulté · Joueur contre IA</span>
        <h1 className="title">{g.name}</h1>
      </div>

      <div className="section-label fade-up d1">Choisissez le niveau</div>
      <div className="grid grid--3 fade-up d1">
        {DIFFICULTIES.map((d) => (
          <div key={d.id} className="pick pick--center pick--level" onClick={() => go('setup', { difficulty: d.id })}>
            <div className="pick__title">{d.label}</div>
          </div>
        ))}
      </div>
    </div>
  )
}
