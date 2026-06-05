import { useGameEngine } from '../lib/useGame'
import { QUIXO_BORDER, GAMES } from '../lib/games'
import { QuixoX, QuixoO, QuixoNeutral } from './Pawn'
import GamePanel from './GamePanel'
import BoardStatus from './BoardStatus'
import EndModal from './EndModal'

const SIZE = 5
const PX = GAMES.quixo.cellPx
const GAP = 8                 // doit correspondre au gap CSS de .board
const STEP = PX + GAP         // distance entre centres de cases (pour le glissement)

// Quixo 4 joueurs : place le point d'orientation près d'un bord selon le siège
// propriétaire (coéquipiers sur des bords opposés). 0=X bas, 2=X haut, 1=O droite, 3=O gauche.
const DOT_POS = ['bottom', 'right', 'top', 'left']
// Quel siège « est assis » de quel côté du plateau (cohérent avec DOT_POS).
const SIDE_SEAT = { bottom: 0, right: 1, top: 2, left: 3 }

// Étiquette d'un joueur sur un bord du plateau (Quixo 4 j.) : le point d'un cube
// pointe vers l'étiquette de son propriétaire. S'illumine quand c'est son tour.
function SeatTag({ side, cfg, turn, colorFor }) {
  const seat = SIDE_SEAT[side]
  const s = cfg.seats[seat]
  if (!s) return null
  const sym = seat % 2 === 0 ? 'X' : 'O'
  return (
    <div className={`seat-tag seat-tag--${side} ${seat === turn ? 'is-turn' : ''}`}>
      <span className="seat-tag__pip" style={{ background: colorFor(sym) }} />
      <span className="seat-tag__name">{s.name}</span>
      <span className="seat-tag__sym">{sym}</span>
    </div>
  )
}

// Décrit le glissement d'une rangée pour le dernier coup : cases concernées
// + sens d'insertion (les cubes partent décalés d'une case et glissent vers 0).
function computeSlide(lm) {
  if (!lm || lm.r0 == null || lm.c0 == null) return null
  const { r0, c0, r1, c1, id } = lm
  const cells = new Set()
  if (r0 === r1) {
    for (let c = Math.min(c0, c1); c <= Math.max(c0, c1); c++) cells.add(`${r0},${c}`)
    return { cells, dx: Math.sign(c1 - c0), dy: 0, id }
  }
  for (let r = Math.min(r0, r1); r <= Math.max(r0, r1); r++) cells.add(`${r},${c0}`)
  return { cells, dx: 0, dy: Math.sign(r1 - r0), id }
}

export default function QuixoBoard({ cfg, go, resume }) {
  const e = useGameEngine(cfg, resume)
  const colorFor = sym => cfg.colors[sym]
  const slide = computeSlide(e.lastMove)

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

  const renderPiece = (v) => {
    if (v === 'X') return <span className="piece"><QuixoX color={colorFor('X')} size={PX * 0.62} /></span>
    if (v === 'O') return <span className="piece"><QuixoO color={colorFor('O')} size={PX * 0.62} /></span>
    return <QuixoNeutral size={PX * 0.42} />
  }

  return (
    <div className="game">
      <GamePanel cfg={cfg} {...e} colorFor={colorFor}
        onRestart={e.restart} onQuit={() => go('home')}
        onUndo={e.undo} canUndo={e.canUndo} />

      <main className="stage">
        <BoardStatus e={e} cfg={cfg} colorFor={colorFor} />

        <div className="board-area">
          {e.fourP && <SeatTag side="top" cfg={cfg} turn={e.turn} colorFor={colorFor} />}
          <div className="board-mid">
            {e.fourP && <SeatTag side="left" cfg={cfg} turn={e.turn} colorFor={colorFor} />}
            <div className="board" style={{ gridTemplateColumns: `repeat(${SIZE}, ${PX}px)`, gridTemplateRows: `repeat(${SIZE}, ${PX}px)` }}>
          {Array.from({ length: SIZE }, (_, r) =>
            Array.from({ length: SIZE }, (_, c) => {
              const k = `${r},${c}`
              const border = QUIXO_BORDER.has(k)
              const v = e.board[r][c]
              const seat = e.dots ? e.dots[r][c] : null
              const isSel = e.selected && e.selected.r === r && e.selected.c === c
              const isDest = e.destSet.has(k)
              const isSource = e.sources.has(k) && !e.selected
              const sliding = slide && slide.cells.has(k)
              const cls = [
                'cell',
                !border ? 'is-blocked'
                  : isSel ? 'is-selected'
                  : isDest ? 'is-move'
                  : isSource ? 'is-source is-play'
                  : 'is-play',
                e.winCells.has(k) ? 'is-win' : '',
                e.changed.has(k) ? 'just-moved' : '',
              ].join(' ')
              return (
                <div key={k} className={cls} style={{ width: PX, height: PX }}
                  onClick={() => border && e.onCell(r, c)}>
                  <div
                    key={sliding ? `s${slide.id}` : 's0'}
                    className={`cube ${sliding ? 'is-sliding' : ''}`}
                    style={sliding ? { '--sx': `${slide.dx * STEP}px`, '--sy': `${slide.dy * STEP}px` } : undefined}>
                    {renderPiece(v)}
                    {/* Le point n'a de sens qu'à 4 joueurs (il départage les coéquipiers). */}
                    {e.fourP && seat != null && (
                      <span className={`orient-dot orient-dot--${DOT_POS[seat]}`}
                        style={{ background: colorFor(v) }} />
                    )}
                  </div>
                </div>
              )
            })
          )}
            </div>
            {e.fourP && <SeatTag side="right" cfg={cfg} turn={e.turn} colorFor={colorFor} />}
          </div>
          {e.fourP && <SeatTag side="bottom" cfg={cfg} turn={e.turn} colorFor={colorFor} />}
        </div>

        <div className="legend">
          <span><span className="swatch swatch--play" /> Bordure jouable</span>
          <span><span className="swatch swatch--move" /> Coup possible</span>
          <span><span className="swatch swatch--blocked" /> Intérieur (non jouable)</span>
        </div>
      </main>

      {e.showEnd && (
        <EndModal cfg={cfg} winner={e.winner} colorFor={colorFor}
          onReplay={e.restart} onMenu={() => go('home')} />
      )}
    </div>
  )
}
