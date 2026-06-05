import { useState } from 'react'
import { GAMES, PALETTE, PALETTE_LIST, typeLabel, DIFFICULTIES } from '../lib/games'
import { setFirstPlayer } from '../api'
import { IconBack, IconPlay, IconCpu, IconCheck, IconLock } from './icons'
import { QometStar, QuixoX, QuixoO } from './Pawn'

function defaultName(type, idx) {
  return type === 'human' ? `Joueur ${idx + 1}` : typeLabel(type)
}
function buildSeats(cfg) {
  return Array.from({ length: cfg.players }, (_, i) => {
    const type = cfg.mode === 'ia' && i !== 0 ? (cfg.difficulty || 'ai_hard') : 'human'
    return { type, name: defaultName(type, i) }
  })
}

export default function SetupScreen({ cfg, go }) {
  const g = GAMES[cfg.game]
  const fourP = cfg.players === 4
  const isQuixo = cfg.game === 'quixo'
  const isCustom = fourP && isQuixo
  const [seats, setSeats] = useState(() => buildSeats(cfg))
  const [colors, setColors] = useState({ X: PALETTE.Bleu, O: PALETTE.Rouge })
  const [firstSeat, setFirstSeat] = useState(0)

  const setSeat = (i, patch) => setSeats(s => s.map((x, k) => (k === i ? { ...x, ...patch } : x)))
  const handleSeatType = (i, newType) => {
    setSeats(prev => {
      const updated = prev.map((x, k) => k === i ? { ...x, type: newType, name: defaultName(newType, k) } : x)
      if (updated.every(s => s.type !== 'human')) {
        return updated.map((x, k) => k === 0 ? { ...x, type: 'human', name: defaultName('human', 0) } : x)
      }
      return updated
    })
  }
  const back = () => {
    if (isCustom) return go('players')
    go(cfg.mode === 'ia' ? 'difficulty' : 'mode')
  }
  const start = () => {
    setFirstPlayer(firstSeat)
    go('play', { seats, colors, firstSeat })
  }

  const groups = [
    { sym: 'X', idxs: seats.map((_, i) => i).filter(i => i % 2 === 0) },
    { sym: 'O', idxs: seats.map((_, i) => i).filter(i => i % 2 === 1) },
  ]
  const SymPiece = ({ sym }) => isQuixo
    ? (sym === 'X' ? <QuixoX color={colors.X} size={28} /> : <QuixoO color={colors.O} size={28} />)
    : <QometStar color={colors[sym]} size={28} />

  const firstBtns = isCustom
    ? [{ label: 'Équipe X', value: 0 }, { label: 'Équipe O', value: 1 }]
    : seats.slice(0, 2).map((s, i) => ({
        label: s.type === 'human' ? (s.name || `Joueur ${i + 1}`) : `Joueur ${i + 1}`,
        value: i,
      }))

  return (
    <div className="screen">
      <div className="topbar">
        <button className="back-btn" onClick={back}><IconBack /> Retour</button>
        <span className="crumbs"><b>{g.name}</b> · Configuration</span>
      </div>

      <div className="screen__head fade-up">
        <span className="eyebrow">{fourP ? 'Configuration · Équipes' : 'Configuration'}</span>
        <h1 className="title">{g.name}</h1>
      </div>

      <div className="grid grid--2" style={{ maxWidth: 820 }}>
        {groups.map((grp, gi) => (
          <div key={grp.sym} className={`card fade-up d${gi + 1}`} style={{ textAlign: 'left' }}>
            <div className="row" style={{ marginBottom: '1rem' }}>
              <SymPiece sym={grp.sym} />
              <div>
                <div style={{ fontFamily: 'var(--font-title)', fontWeight: 700 }}>
                  {fourP ? `Équipe ${grp.sym}` : `Joueur ${gi + 1}`}
                </div>
                {isQuixo && <div className="muted" style={{ fontSize: '.72rem' }}>Symbole {grp.sym}</div>}
              </div>
            </div>

            <span className="label">Couleur</span>
            <div className="swatch-grid">
              {PALETTE_LIST.map(name => {
                const hex = PALETTE[name]
                const taken = colors[grp.sym === 'X' ? 'O' : 'X'] === hex
                const active = colors[grp.sym] === hex
                return (
                  <button key={name}
                    title={taken ? `${name} — prise par l'autre ${fourP ? 'équipe' : 'joueur'}` : name}
                    className={`swatch-btn ${active ? 'is-active' : ''} ${taken ? 'is-taken' : ''}`}
                    style={{ background: hex }}
                    onClick={() => !taken && setColors(c => ({ ...c, [grp.sym]: hex }))}>
                    {active && <span className="swatch-mark"><IconCheck size={18} /></span>}
                    {taken && <span className="swatch-mark swatch-mark--lock"><IconLock size={15} /></span>}
                  </button>
                )
              })}
            </div>

            <div className="col">
              {grp.idxs.map(i => {
                const s = seats[i]
                if (!isCustom) {
                  if (s.type === 'human') {
                    return (
                      <div key={i} className="col" style={{ gap: '.3rem' }}>
                        {fourP && <span className="label" style={{ marginBottom: 0 }}>Siège {i + 1}</span>}
                        <input className="field" value={s.name}
                          onChange={e => setSeat(i, { name: e.target.value })} />
                      </div>
                    )
                  }
                  return (
                    <div key={i} className="row" style={{ justifyContent: 'space-between', background: 'var(--raised)', padding: '.7rem .9rem', borderRadius: 'var(--r-sm)' }}>
                      <span className="row" style={{ gap: '.5rem', color: 'var(--dim)' }}><IconCpu size={18} /> {typeLabel(s.type)}</span>
                      {fourP && <span className="muted" style={{ fontSize: '.72rem' }}>Siège {i + 1}</span>}
                    </div>
                  )
                }
                return (
                  <div key={i} className="col" style={{ gap: '.3rem' }}>
                    <span className="label" style={{ marginBottom: 0 }}>Siège {i + 1}</span>
                    <select className="field" value={s.type} onChange={e => handleSeatType(i, e.target.value)}>
                      <option value="human">Humain</option>
                      {DIFFICULTIES.map(d => <option key={d.id} value={d.id}>IA · {d.label}</option>)}
                    </select>
                    {s.type === 'human'
                      ? <input className="field" value={s.name} onChange={e => setSeat(i, { name: e.target.value })} />
                      : <div className="row" style={{ justifyContent: 'space-between', background: 'var(--raised)', padding: '.7rem .9rem', borderRadius: 'var(--r-sm)' }}>
                          <span className="row" style={{ gap: '.5rem', color: 'var(--dim)' }}><IconCpu size={18} /> {typeLabel(s.type)}</span>
                          <span className="muted" style={{ fontSize: '.72rem' }}>Siège {i + 1}</span>
                        </div>
                    }
                  </div>
                )
              })}
            </div>
          </div>
        ))}
      </div>

      <div className="section-label fade-up d3">Qui commence ?</div>
      <div className="orient__btns fade-up d3" style={{ maxWidth: 820, justifyContent: 'center', gap: '1rem' }}>
        {firstBtns.map(opt => (
          <button key={opt.value}
            className={`orient__btn ${firstSeat === opt.value ? 'is-active' : ''}`}
            style={{ flex: '0 0 auto', padding: '.65rem 2rem', fontSize: '.9rem' }}
            onClick={() => setFirstSeat(opt.value)}>
            {opt.label}
          </button>
        ))}
      </div>

      <button className="btn btn--primary btn--lg fade-up d3" onClick={start}>
        <IconPlay /> Commencer la partie
      </button>
    </div>
  )
}
