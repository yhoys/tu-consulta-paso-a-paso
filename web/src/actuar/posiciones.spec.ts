import { describe, expect, it } from 'vitest'
import { posicionActual } from './posiciones'

describe('posicionActual', () => {
  it.each([
    [undefined, 1],
    ['2', 2],
    ['ultimo', 3],
    ['99', 3],
    ['0', 1],
    ['-4', 1],
    ['hola', 1],
    ['1.5', 1],
  ])('con m=%s queda en %i de 3', (m, esperada) => {
    expect(posicionActual(m, 3)).toBe(esperada)
  })
})
