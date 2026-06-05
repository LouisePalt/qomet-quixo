import { useState } from 'react'
import { GAMES, typeLabel } from '../lib/games'
import { QometStar, QuixoX, QuixoO } from './Pawn'
import { IconRefresh, IconClose, IconUndo } from './icons'
import ConfirmModal from './ConfirmModal'

function SeatPiece({ game, sym, color, size = 30 }) {
  if (game === 'qomet') return <QometStar color={color} size={size} />
  return sym === 'X' ? <QuixoX color={color} size={size} /> : <QuixoO color={color} size={size} />
}

export default function GamePanel({ cfg, turn, status, winner, aiThinking, selected, error, colorFor, reserves, onRestart, onQuit,
  isHumanTurn, orientTeammate, setOrientTeammate, onUndo, canUndo }) {
  const g = GAMES[cfg.game]
  const fourP = cfg.players === 4
  const [askQuit, setAskQuit] = useState(false)
  const [askRestart, setAskRestart] = useState(false)
  // Quixo 4 j. : choix de l'orientation du point (vers soi ou vers le coéquipier).
  const showOrient = cfg.game === 'quixo' && fourP && isHumanTurn
  const teammate = showOrient ? cfg.seats[(turn + 2) % 4] : null
  const orientColor = showOrient ? colorFor(turn % 2 === 0 ? 'X' : 'O') : null

  return (
    <aside className="panel">
      <div className="panel__title">{g.name}</div>

      <div className="col">
        {cfg.seats.map((s, i) => {
          const sym = i % 2 === 0 ? 'X' : 'O'
          const color = colorFor(sym)
          const reserve = reserves ? reserves[sym] : null
          return (
            <div key={i} className={`pcard ${i === turn && !winner ? 'is-turn' : ''}`}>
              <div className="pcard__row">
                <div>
                  <div className="pcard__name">{s.name}</div>
                  {fourP && <div className="pcard__team">Équipe {sym}</div>}
                  <div className="pcard__sub">{typeLabel(s.type)}{cfg.game === 'quixo' ? ` · symbole ${sym}` : ''}</div>
                </div>
                <SeatPiece game={cfg.game} sym={sym} color={color} />
              </div>
              {reserve != null && (
                <div className="pcard__row" style={{ justifyContent: 'flex-start', gap: '.5rem' }}>
                  <span className="pcard__sub">Réserve</span>
                  <span style={{ color: 'var(--accent)', fontWeight: 700 }}>{reserve}</span>
                  <span className="reserve">
                    {Array.from({ length: Math.max(0, reserve) }).map((_, k) => (
                      <QometStar key={k} color={color} size={12} glow={false} />
                    ))}
                  </span>
                </div>
              )}
            </div>
          )
        })}
      </div>

      {showOrient && (
        <div className="orient">
          <div className="orient__label">Orientation du point</div>
          <div className="orient__btns">
            <button
              className={`orient__btn ${!orientTeammate ? 'is-active' : ''}`}
              onClick={() => setOrientTeammate(false)}>
              <span className="orient__pip" style={{ background: orientColor }} />
              Vers moi
            </button>
            <button
              className={`orient__btn ${orientTeammate ? 'is-active' : ''}`}
              onClick={() => setOrientTeammate(true)}>
              <span className="orient__pip" style={{ background: orientColor }} />
              Vers {teammate ? teammate.name : 'coéquipier'}
            </button>
          </div>
        </div>
      )}

      {error && <div className="errbox">{error}</div>}

      <div className="col">
        <button className="btn btn--danger btn--block" onClick={() => setAskRestart(true)}><IconRefresh /> Recommencer</button>
        <button className="btn btn--block" onClick={onUndo} disabled={!canUndo}><IconUndo /> Annuler le coup</button>
        <button className="btn btn--danger btn--block" onClick={() => setAskQuit(true)}><IconClose /> Quitter</button>
      </div>

      <div className="note">
        <b>Règles</b>
        {g.rules.map((r, i) => <div key={i}>• {r}</div>)}
      </div>

      {askQuit && (
        <ConfirmModal
          title="Quitter la partie ?"
          message="La partie en cours sera abandonnée."
          confirmLabel="Quitter"
          cancelLabel="Continuer"
          onConfirm={onQuit}
          onCancel={() => setAskQuit(false)}
        />
      )}
      {askRestart && (
        <ConfirmModal
          title="Recommencer la partie ?"
          message="La partie en cours sera recommencée."
          confirmLabel="Recommencer"
          cancelLabel="Continuer"
          onConfirm={() => { setAskRestart(false); onRestart() }}
          onCancel={() => setAskRestart(false)}
        />
      )}
    </aside>
  )
}
