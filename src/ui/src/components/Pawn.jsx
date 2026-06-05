// Pièces dessinées en SVG (aucun emoji).

// Étoile QOMET
export function QometStar({ color, size = 60, glow = true }) {
  return (
    <svg width={size} height={size} viewBox="0 0 100 100"
      style={glow ? { filter: `drop-shadow(0 3px 9px ${color}99)` } : undefined}>
      <polygon
        points="50,4 58,32 85,18 71,44 97,50 71,56 85,82 58,68 50,96 42,68 15,82 29,56 3,50 29,44 15,18 42,32"
        fill={color} stroke="rgba(255,255,255,.4)" strokeWidth="2" />
      <polygon
        points="50,20 55,38 72,30 63,46 80,50 63,54 72,70 55,62 50,80 45,62 28,70 37,54 20,50 37,46 28,30 45,38"
        fill="rgba(255,255,255,.18)" />
    </svg>
  )
}

// Croix QUIXO (avec point d'orientation)
export function QuixoX({ color, size = 64 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 100 100"
      style={{ filter: `drop-shadow(0 3px 9px ${color}88)` }}>
      <line x1="22" y1="22" x2="78" y2="78" stroke={color} strokeWidth="12" strokeLinecap="round" />
      <line x1="78" y1="22" x2="22" y2="78" stroke={color} strokeWidth="12" strokeLinecap="round" />
    </svg>
  )
}

// Rond QUIXO
export function QuixoO({ color, size = 64 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 100 100"
      style={{ filter: `drop-shadow(0 3px 9px ${color}88)` }}>
      <circle cx="50" cy="50" r="28" fill="none" stroke={color} strokeWidth="12" />
    </svg>
  )
}

// Cube neutre QUIXO
export function QuixoNeutral({ size = 50 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 100 100" style={{ opacity: .5 }}>
      <rect x="14" y="14" width="72" height="72" rx="16"
        fill="rgba(255,255,255,.04)" stroke="var(--line)" strokeWidth="3" strokeDasharray="7,6" />
    </svg>
  )
}

// Affiche la bonne pièce selon le jeu, la valeur de case et la couleur d'équipe.
export function Piece({ game, value, colorFor, size }) {
  if (value === '.' ) return null
  if (game === 'qomet') {
    const c = colorFor(value)
    return c ? <span className="piece"><QometStar color={c} size={size} /></span> : null
  }
  // quixo
  if (value === 'X') return <span className="piece"><QuixoX color={colorFor('X')} size={size} /></span>
  if (value === 'O') return <span className="piece"><QuixoO color={colorFor('O')} size={size} /></span>
  return null
}