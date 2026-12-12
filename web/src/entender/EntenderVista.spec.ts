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

describe('Entender en voz alta', () => {
  it('ofrece escuchar la explicación con su audio grabado, sin sonar solo', async () => {
    const consulta = structuredClone(consultas.presion)
    consulta.audios.entender = '/audios/entender.mp3'
    simularApi(consulta)
    const { pantalla } = await montarEn(RUTA)
    const control = pantalla.getComponent({ name: 'ControlAudio' })

    expect(control.props('url')).toBe('/audios/entender.mp3')
    for (const frase of ['Qué le encontraron', ...consulta.explicacion]) expect(control.props('texto')).toContain(frase)
    expect(control.findAll('button').map((b) => b.text())).toEqual(['Escuchar', 'Repetir'])
    expect(window.speechSynthesis.speak).not.toHaveBeenCalled()
  })
})
