import { IconTrophy, IconRefresh, IconClose } from './icons'
import { QometStar, QuixoX, QuixoO } from './Pawn'

export default function EndModal({ cfg, winner, colorFor, onReplay, onMenu }) {
  const fourP = cfg.players === 4
  const draw = !winner

  let title = 'Match nul'
  if (winner) title = fourP ? `Équipe ${winner}` : cfg.seats[winner === 'X' ? 0 : 1].name

  const sub = draw ? 'Aucun alignement possible.'
    : cfg.game === 'qomet' ? 'Carré parfait formé.'
    : 'Cinq pions alignés.'

  const Champion = () => {
    if (draw) return <IconTrophy size={44} />
    const c = colorFor(winner)
    if (cfg.game === 'qomet') return <QometStar color={c} size={52} />
    return winner === 'X' ? <QuixoX color={c} size={48} /> : <QuixoO color={c} size={48} />
  }

  return (
    <div className="overlay">
      <div className="end-modal">
        <div className="end-modal__eyebrow"><IconTrophy size={15} /> Partie terminée</div>
        <div className="end-modal__champ"><Champion /></div>
        <h2 className="end-modal__title">{title}</h2>
        <p className="end-modal__sub">{draw ? sub : <>{fourP ? 'remporte la partie' : 'l’emporte'} · {sub}</>}</p>
        <div className="end-modal__btns">
          <button className="btn btn--primary btn--block" onClick={onReplay}><IconRefresh /> Rejouer</button>
          <button className="btn btn--ghost btn--block" onClick={onMenu}><IconClose /> Menu</button>
        </div>
      </div>
    </div>
  )
}
