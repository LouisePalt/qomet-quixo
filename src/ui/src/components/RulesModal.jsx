import { GAMES } from '../lib/games'
import { IconClose } from './icons'

// Accent + lettre par jeu (or pour Qomet, violet pour Quixo) — pour colorer la modale.
const META = {
  qomet: { accent: '#f5c842', accent2: '#e07b00', letter: 'Q' },
  quixo: { accent: '#b074ff', accent2: '#7c3aed', letter: 'X' },
}

// Modale des règles d'un jeu (ouverte depuis l'accueil). Fermeture au clic sur l'overlay.
export default function RulesModal({ gameKey, onClose }) {
  const g = GAMES[gameKey]
  const m = META[gameKey] || META.qomet
  const themed = {
    '--accent': m.accent,
    '--accent-2': m.accent2,
    '--accent-soft': m.accent + '22',
    '--accent-grad': `linear-gradient(135deg, ${m.accent}, ${m.accent2})`,
  }
  return (
    <div className="overlay" onClick={onClose}>
      <div className="rules-modal" style={themed} onClick={e => e.stopPropagation()}>
        <button className="rules-modal__close" onClick={onClose} aria-label="Fermer">
          <IconClose size={20} />
        </button>

        <div className="rules-modal__head">
          <div className="rules-modal__icon">{m.letter}</div>
          <div>
            <div className="rules-modal__eyebrow">Règles du jeu</div>
            <h2 className="rules-modal__title">{g.name}</h2>
          </div>
        </div>

        <p className="rules-modal__tag">{g.tagline}</p>

        <ol className="rules-modal__list">
          {g.rules.map((r, i) => (
            <li key={i}>
              <span className="rules-modal__num">{i + 1}</span>
              <span className="rules-modal__text">{r}</span>
            </li>
          ))}
        </ol>

        <button className="btn btn--primary btn--block" onClick={onClose}>J'ai compris</button>
      </div>
    </div>
  )
}
