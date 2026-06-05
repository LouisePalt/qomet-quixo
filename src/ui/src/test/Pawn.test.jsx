import { describe, it, expect } from 'vitest'
import { render } from '@testing-library/react'
import { QometStar, QuixoX, QuixoO } from '../components/Pawn'

describe('QometStar', () => {
  it('rend un SVG avec la couleur passée en prop (polygon fill)', () => {
    const { container } = render(<QometStar color="#ff0000" glow={false} />)
    expect(container.querySelector('svg')).toBeInTheDocument()
    expect(container.querySelector('polygon')).toHaveAttribute('fill', '#ff0000')
  })
})

describe('QuixoX', () => {
  it('rend un SVG avec la couleur passée en prop (line stroke)', () => {
    const { container } = render(<QuixoX color="#0000ff" />)
    expect(container.querySelector('svg')).toBeInTheDocument()
    expect(container.querySelector('line')).toHaveAttribute('stroke', '#0000ff')
  })
})

describe('QuixoO', () => {
  it('rend un SVG avec la couleur passée en prop (circle stroke)', () => {
    const { container } = render(<QuixoO color="#00ff00" />)
    expect(container.querySelector('svg')).toBeInTheDocument()
    expect(container.querySelector('circle')).toHaveAttribute('stroke', '#00ff00')
  })
})
