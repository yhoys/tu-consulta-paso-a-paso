import { describe, expect, it, vi } from 'vitest'
import { consultas, respuesta, simularApi } from '../../pruebas/montar'
import { ConsultaNoDisponible, obtenerConsulta } from './api'

describe('obtenerConsulta', () => {
  it('pide la consulta al mismo dominio y la devuelve', async () => {
    const pedir = simularApi()
    await expect(obtenerConsulta('presion-arterial')).resolves.toEqual(consultas.presion)
    expect(pedir).toHaveBeenCalledWith('/api/consultas/presion-arterial', expect.anything())
  })

  it.each([404, 500])('un %i lanza ConsultaNoDisponible', async (status) => {
    vi.stubGlobal('fetch', async () => respuesta({ error: 'x' }, status))
    await expect(obtenerConsulta('presion-arterial')).rejects.toBeInstanceOf(ConsultaNoDisponible)
  })

  it('un error de red lanza ConsultaNoDisponible', async () => {
    vi.stubGlobal('fetch', async () => Promise.reject(new TypeError('sin red')))
    await expect(obtenerConsulta('presion-arterial')).rejects.toBeInstanceOf(ConsultaNoDisponible)
  })

  it.each([
    ['texto que no es JSON', new Response('<!doctype html>')],
    ['JSON que no es una consulta', respuesta({ hola: 1 })],
    ['otra consulta', respuesta({ ...consultas.diabetes })],
  ])('una respuesta 200 con %s lanza ConsultaNoDisponible', async (_, cuerpo) => {
    vi.stubGlobal('fetch', async () => cuerpo)
    await expect(obtenerConsulta('presion-arterial')).rejects.toBeInstanceOf(ConsultaNoDisponible)
  })

  it.each(['otro', '../secreto', ''])('no pide el id inválido "%s"', async (id) => {
    const pedir = simularApi()
    await expect(obtenerConsulta(id)).rejects.toBeInstanceOf(ConsultaNoDisponible)
    expect(pedir).not.toHaveBeenCalled()
  })
})
