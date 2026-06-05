import { useGameEngine } from '../lib/useGame'
import { QOMET_CELLS, GAMES, QOMET_PAWNS } from '../lib/games'
import { QometStar } from './Pawn'
import GamePanel from './GamePanel'
import BoardStatus from './BoardStatus'
import EndModal from './EndModal'

const SIZE = 7
const PX = GAMES.qomet.cellPx

export default function QometBoard({ cfg, go, reset, resume }) {
  const e = useGameEngine(cfg, resume)
  const colorFor = sym => cfg.colors[sym]

  if (e.status === 'loading') {
    return <div className="center-screen"><div className="spinner" /></div>
  }
  if (e.status === 'error') {
    return (
      <div className="center-screen">
        <div className="card col" style={{ alignItems: 'center', maxWidth: 420 }}>
          <p className="muted" style={{ textAlign: 'center' }}>{e.error}</p>
          <div className="row">
            <button className="btn btn--primary" onClick={e.restart}>Réessayer</button>
            <button className="btn btn--ghost" onClick={() => go('home')}>Menu</button>
          </div>
        </div>
      </div>
    )
  }

  // réserve = (pions de départ) − pions de la couleur posés sur le plateau
  const counts = { X: 0, O: 0 }
  e.board.flat().forEach(v => { if (v === 'X') counts.X++; else if (v === 'O') counts.O++ })
  const reserves = { X: QOMET_PAWNS - counts.X, O: QOMET_PAWNS - counts.O }

  return (
    <div className="game">
      <GamePanel cfg={cfg} {...e} colorFor={colorFor} reserves={reserves}
        onRestart={e.restart} onQuit={() => go('home')}
        onUndo={e.undo} canUndo={e.canUndo} />

      <main className="stage">
        <BoardStatus e={e} cfg={cfg} colorFor={colorFor} />

        <div className="board" style={{ gridTemplateColumns: `repeat(${SIZE}, ${PX}px)`, gridTemplateRows: `repeat(${SIZE}, ${PX}px)` }}>
          {Array.from({ length: SIZE }, (_, r) =>
            Array.from({ length: SIZE }, (_, c) => {
              const k = `${r},${c}`
              const valid = QOMET_CELLS.has(k)
              const v = e.board[r][c]
              const isSel = e.selected && e.selected.r === r && e.selected.c === c
              const isDest = e.destSet.has(k)
              const isSource = e.sources.has(k) && !e.selected
              const isPlace = e.placeable.has(k) && !e.selected
              const cls = [
                'cell',
                !valid ? 'is-void'
                  : isSel ? 'is-selected'
                  : isDest ? 'is-move'
                  : isSource ? 'is-source is-play'
                  : isPlace ? 'is-place'
                  : 'is-play',
                e.winCells.has(k) ? 'is-win' : '',
                e.changed.has(k) && valid ? 'just-moved' : '',
              ].join(' ')
              return (
                <div key={k} className={cls} style={{ width: PX, height: PX }}
                  onClick={() => valid && e.onCell(r, c)}>
                  {(v === 'X' || v === 'O') &&
                    <span className="piece"><QometStar color={colorFor(v)} size={PX * 0.66} /></span>}
                </div>
              )
            })
          )}
        </div>

        <div className="legend">
          <span><span className="swatch swatch--play" /> Case jouable</span>
          <span><span className="swatch swatch--move" /> Coup possible (dépôt / déplacement)</span>
          <span className="muted">Les cases hors de l’étoile ne sont pas jouables</span>
        </div>
      </main>

      {e.showEnd && (
        <EndModal cfg={cfg} winner={e.winner} colorFor={colorFor}
          onReplay={e.restart} onMenu={() => go('home')} />
      )}
    </div>
  )
}