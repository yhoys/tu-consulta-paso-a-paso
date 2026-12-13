import { describe, expect, it } from 'vitest'
import { consultas, montarEn, simularApi } from '../../pruebas/montar'

describe('Alarmas', () => {
  it('muestra todas las alarmas juntas y el enlace para llamar al 123', async () => {
    simularApi()
    const { pantalla } = await montarEn('/consulta/presion-arterial/alarmas')

    expect(pantalla.findAll('.alarma strong').map((a) => a.text())).toEqual(consultas.presion.alarmas.map((a) => a.titulo))
    expect(pantalla.get('a[href="tel:123"]').text()).toBe('Llamar al 123')
    expect(pantalla.findAll('.avance a').map((a) => a.attributes('href'))).toEqual([
      '/consulta/presion-arterial/recordar',
      '/consulta/presion-arterial/actuar?m=ultimo',
    ])
    expect(pantalla.get('.frase').text()).toBe('Si le pasa cualquiera de estas cosas, llame al 123.')
  })

  it('lee en voz alta las señales conectadas y el número dígito por dígito', async () => {
    simularApi()
    const { pantalla } = await montarEn('/consulta/presion-arterial/alarmas')

    expect(pantalla.findComponent({ name: 'ControlAudio' }).props('texto')).toBe(
      'Cuándo pedir ayuda ya. Llame al uno, dos, tres si le pasa cualquiera de estas cosas. ' +
        'Primera señal: dolor en el pecho, presión o ardor que no se quita. ' +
        'Segunda señal: le cuesta respirar, aun estando en reposo. ' +
        'Tercera señal: dolor de cabeza muy fuerte, que empieza de repente. ' +
        'Cuarta señal: no puede hablar o mover un lado, de la cara, el brazo o la pierna.',
    )
  })

  it('no falla si llegan más señales que ordinales y cada una termina en un solo punto', async () => {
    simularApi({ ...consultas.presion, alarmas: Array(12).fill({ titulo: 'Fiebre', detalle: 'Alta..' }) })
    const { pantalla } = await montarEn('/consulta/presion-arterial/alarmas')

    expect(pantalla.findComponent({ name: 'ControlAudio' }).props('texto')).toContain(
      'Décima señal: fiebre, alta. Señal 11: fiebre, alta. Señal 12: fiebre, alta.',
    )
  })
})
