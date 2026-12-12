import { describe, expect, it, vi } from 'vitest'
import { consultas, montarEn, respuesta, simularApi } from '../../pruebas/montar'

const RUTA = '/consulta/presion-arterial/entender'

describe('Entender', () => {
  it('muestra cada frase de la explicación en su tarjeta', async () => {
    simularApi()
    const { pantalla } = await montarEn(RUTA)

    expect(pantalla.get('h1').text()).toBe('Qué le encontraron')
    expect(pantalla.findAll('.tarjeta .frase').map((f) => f.text())).toEqual(consultas.presion.explicacion)
  })

  it('avanza a Actuar y vuelve a Elegir', async () => {
    simularApi()
    const { pantalla } = await montarEn(RUTA)
    const enlaces = pantalla.findAll('.avance a')

    expect(enlaces.map((e) => [e.text(), e.attributes('href')])).toEqual([
      ['Siguiente', '/consulta/presion-arterial/actuar'],
      ['Volver', '/'],
    ])
  })

  it('si falla, "Intentar otra vez" vuelve a pedir y muestra la consulta', async () => {
    const pedir = vi
      .fn()
      .mockResolvedValueOnce(respuesta({ error: 'interno' }, 500))
      .mockResolvedValueOnce(respuesta(consultas.presion))
    vi.stubGlobal('fetch', pedir)
    const { pantalla, ir } = await montarEn(RUTA)
    expect(pantalla.get('h1').text()).toBe('Algo salió mal')

    await ir(() => pantalla.get('button.accion-principal').trigger('click'))

    expect(pedir).toHaveBeenCalledTimes(2)
    expect(pantalla.get('h1').text()).toBe('Qué le encontraron')
    expect(document.activeElement).toBe(pantalla.get('h1').element)
  })
})
