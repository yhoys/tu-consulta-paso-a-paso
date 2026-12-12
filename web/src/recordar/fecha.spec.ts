import { describe, expect, it } from 'vitest'
import { formatearFecha } from './fecha'

describe('formatearFecha', () => {
  it('escribe una fecha ISO como en el diseño, sin correrse de día', () => {
    expect(formatearFecha('2027-01-12')).toBe('Martes 12 de enero de 2027')
  })

  it.each(['Martes 12 de enero de 2027', '2027-13-45', ''])('deja "%s" como llega', (texto) => {
    expect(formatearFecha(texto)).toBe(texto)
  })
})
