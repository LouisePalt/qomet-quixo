// Métadonnées des deux jeux + constantes partagées par les composants React.

export const QOMET_CELLS = new Set([
  '0,0', '0,3', '0,6',
  '1,1', '1,3', '1,5',
  '2,2', '2,3', '2,4',
  '3,0', '3,1', '3,2', '3,3', '3,4', '3,5', '3,6',
  '4,2', '4,3', '4,4',
  '5,1', '5,3', '5,5',
  '6,0', '6,3', '6,6',
])

export const QUIXO_BORDER = new Set([
  '0,0', '0,1', '0,2', '0,3', '0,4',
  '1,0', '1,4',
  '2,0', '2,4',
  '3,0', '3,4',
  '4,0', '4,1', '4,2', '4,3', '4,4',
])

// Palette de couleurs choisissables (libellé -> hex)
export const PALETTE = {
  Bleu: '#4a8ff5', Rouge: '#e0484f', Vert: '#46d17f', Violet: '#a855f7',
  Orange: '#f0902a', Rose: '#ee5aa0', Jaune: '#e7c93a', Cyan: '#33c2d6',
}
export const PALETTE_LIST = Object.keys(PALETTE)
export const AI_COLOR = '#9b7be6'

// Niveaux d'IA (conformes au Rapport n°2)
export const DIFFICULTIES = [
  { id: 'ai_easy', label: 'Facile',  desc: 'Coups aléatoires parmi les coups valides.', tag: 'Détente',   tone: 'good' },
  { id: 'ai_mid',  label: 'Moyen',   desc: 'Règles simples : privilégie et bloque.',    tag: null,          tone: '' },
  { id: 'ai_hard', label: 'Difficile', desc: 'Minimax α-β : anticipe vos coups.',        tag: 'Expert',     tone: '' },
]

// Réserve de départ QOMET (règle officielle : 7 étoiles par joueur)
export const QOMET_PAWNS = 7

// Libellé clair d'un type de joueur ("Humain", "IA · Facile", ...)
export function typeLabel(type) {
  if (type === 'human') return 'Humain'
  const d = DIFFICULTIES.find(x => x.id === type)
  return d ? `IA · ${d.label}` : 'IA'
}

export const GAMES = {
  qomet: {
    key: 'qomet',
    name: 'QOMET',
    size: 7,
    cellPx: 84,
    tagline: 'Topologie en étoile — formez un carré',
    bullets: ['Grille 7×7, 25 cases jouables', 'Formez un carré de 4 pions', 'Déposez, déplacez ou poussez'],
    rules: [
      'Déposez un pion de votre réserve sur une case vide',
      'Ou déplacez un de vos pions d’une case (8 directions)',
      'Une case occupée peut être poussée / éjectée',
      'Formez un carré de 4 pions de votre couleur pour gagner',
    ],
    maxPlayers: 2,
  },
  quixo: {
    key: 'quixo',
    name: 'QUIXO',
    size: 5,
    cellPx: 104,
    tagline: 'Poussez les cubes — alignez-en 5',
    bullets: ['Plateau 5×5, bordure jouable', 'Alignez 5 cubes à votre symbole', 'Système pousse-pousse'],
    rules: [
      'Prenez un cube neutre ou à votre symbole, en bordure',
      'Réinsérez-le au bout d’une rangée ou colonne (pousse)',
      'Alignez 5 cubes (ligne, colonne ou diagonale)',
      'À 4 joueurs : 2 équipes de 2 (symboles X / O partagés)',
    ],
    maxPlayers: 4,
  },
}