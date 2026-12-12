import { describe, expect, it } from 'vitest'
import { unirFrases } from './unirFrases'

describe('unirFrases', () => {
  it('une con punto solo donde hace falta y omite lo vacío', () => {
    expect(unirFrases(['Qué debe hacer', '', '¿Cuándo?', 'Listo.'])).toBe('Qué debe hacer. ¿Cuándo? Listo.')
  })
})
