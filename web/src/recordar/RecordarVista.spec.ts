import { describe, expect, it } from 'vitest'
import { consultas, montarEn, simularApi } from '../../pruebas/montar'

describe('Recordar', () => {
  it('muestra la cita, las preguntas y el paso a la hoja impresa', async () => {
    simularApi()
    const { pantalla } = await montarEn('/consulta/presion-arterial/recordar')

    expect(pantalla.text()).toContain('Paso 4 de 4: Recordar')
    expect(pantalla.findAll('li').map((l) => l.text())).toEqual(expect.arrayContaining(consultas.presion.preguntas))
    expect(pantalla.get('a.accion-principal').attributes('href')).toBe('/consulta/presion-arterial/hoja')
    expect(pantalla.findAll('.avance a').map((a) => [a.text(), a.attributes('href')])).toEqual([
      ['Terminar', '/'],
      ['Volver', '/consulta/presion-arterial/alarmas'],
    ])
  })

  it('sin cita no muestra la tarjeta de cita', async () => {
    simularApi({ ...consultas.presion, cita: null })
    const { pantalla } = await montarEn('/consulta/presion-arterial/recordar')
    expect(pantalla.text()).not.toContain('Próxima cita')
  })
})
