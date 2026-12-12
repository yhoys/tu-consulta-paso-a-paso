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
  })
})
