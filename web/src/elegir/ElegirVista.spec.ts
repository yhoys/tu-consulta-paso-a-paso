import { describe, expect, it } from 'vitest'
import { montarEn, simularApi } from '../../pruebas/montar'

describe('Elegir', () => {
  it('muestra tres consultas habilitadas, cada una como un solo enlace', async () => {
    const pedir = simularApi()
    const { pantalla } = await montarEn('/')
    const tarjetas = pantalla.findAll('a.tarjeta')

    expect(pantalla.get('h1').text()).toBe('¿Qué consulta quiere entender?')
    expect(pantalla.text()).toContain('Paso 1 de 4: Elegir')
    expect(tarjetas.map((t) => t.attributes('href'))).toEqual([
      '/consulta/presion-arterial/entender',
      '/consulta/diabetes-tipo-2/entender',
      '/consulta/infeccion-respiratoria/entender',
    ])
    expect(tarjetas.every((t) => t.text().includes('Ver esta consulta'))).toBe(true)
    expect(tarjetas[1].text()).toContain('Julián, 59 años. Azúcar en la sangre.')
    expect(pantalla.find('.tarjeta.es-deshabilitado').exists()).toBe(false)
    expect(pedir).not.toHaveBeenCalled()
  })
})
