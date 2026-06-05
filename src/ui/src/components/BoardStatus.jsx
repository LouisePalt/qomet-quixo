import { IconBrain, IconArrowRight } from './icons'

// Bandeau de message au-dessus du plateau : erreur > victoire > IA > sélection > tour courant.
export default function BoardStatus({ e, cfg, colorFor }) {
  const fourP = cfg.players === 4
  const current = cfg.seats[e.turn]
  const sym = e.turn % 2 === 0 ? 'X' : 'O'

  let tone = 'turn'
  let content

  if (e.error) {
    tone = 'bad'
    content = e.error
  } else if (e.winner) {
    tone = 'win'
    content = fourP ? `Équipe ${e.winner} gagne !`
      : `${cfg.seats[e.winner === 'X' ? 0 : 1].name} gagne !`
  } else if (e.aiThinking) {
    tone = 'ai'
    content = <><IconBrain size={18} /> L’IA réfléchit…</>
  } else if (e.selected) {
    tone = 'pick'
    // Qomet : si la propre case du pion sélectionné est une destination valide,
    // c'est qu'il peut s'auto-éjecter → on propose l'action directement.
    const ownKey = `${e.selected.r},${e.selected.c}`
    const canEject = cfg.game === 'qomet' && e.destSet && e.destSet.has(ownKey)
    content = (
      <>
        Choisissez une case
        {canEject && (
          <>
            {' ou '}
            <button className="board-status__eject"
              onClick={() => e.onCell(e.selected.r, e.selected.c)}>
              Éjecter ce pion <IconArrowRight size={14} />
            </button>
          </>
        )}
      </>
    )
  } else {
    content = <>Au tour de <b>{current ? current.name : ''}</b></>
  }

  const showDot = tone === 'turn'
  return (
    <div className={`board-status board-status--${tone}`}>
      {showDot && <span className="board-status__dot" style={{ background: colorFor(sym) }} />}
      {content}
    </div>
  )
}
