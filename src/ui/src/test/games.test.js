import { describe, it, expect } from 'vitest'
import { typeLabel, QOMET_CELLS, QUIXO_BORDER } from '../lib/games'

describe('typeLabel', () => {
  it("'human' → 'Humain'", () => expect(typeLabel('human')).toBe('Humain'))
  it("'ai_easy' → 'IA · Facile'", () => expect(typeLabel('ai_easy')).toBe('IA · Facile'))
  it("'ai_mid' → 'IA · Moyen'", () => expect(typeLabel('ai_mid')).toBe('IA · Moyen'))
  it("'ai_hard' → 'IA · Difficile'", () => expect(typeLabel('ai_hard')).toBe('IA · Difficile'))
  it('valeur inconnue → IA', () => expect(typeLabel('unknown')).toBe('IA'))
})

describe('QOMET_CELLS', () => {
  it("contient '3,3'", () => expect(QOMET_CELLS.has('3,3')).toBe(true))
  it("ne contient pas '0,1'", () => expect(QOMET_CELLS.has('0,1')).toBe(false))
})

describe('QUIXO_BORDER', () => {
  it("contient '0,0'", () => expect(QUIXO_BORDER.has('0,0')).toBe(true))
  it("ne contient pas '2,2'", () => expect(QUIXO_BORDER.has('2,2')).toBe(false))
})
