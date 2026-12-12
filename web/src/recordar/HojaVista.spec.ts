import { describe, expect, it } from 'vitest'
import { consultas, montarEn, simularApi } from '../../pruebas/montar'

const casos = [
  ['presion-arterial', consultas.presion],
  ['diabetes-tipo-2', consultas.diabetes],
  ['infeccion-respiratoria', consultas.infeccion],
] as const

describe('Hoja impresa', () => {
  it.each(casos)('incluye todos los medicamentos y todas las alarmas de %s', async (id, consulta) => {
    simularApi(consulta)
    const { pantalla } = await montarEn(`/consulta/${id}/hoja`)
    const hoja = pantalla.get('main.hoja')

    expect(hoja.findAll('tbody th').map((t) => t.text())).toEqual(consulta.medicamentos.map((m) => m.nombre))
    for (const medicamento of consulta.medicamentos) {
      expect(hoja.text()).toContain(medicamento.cuanto)
      expect(hoja.text()).toContain(medicamento.hora)
      expect(hoja.text()).toContain(medicamento.frecuencia)
    }
    for (const alarma of consulta.alarmas) {
      expect(hoja.text()).toContain(alarma.titulo)
      expect(hoja.text()).toContain(alarma.detalle)
    }
    for (const texto of [...consulta.cuidados, ...consulta.examenes, ...consulta.preguntas]) {
      expect(hoja.text()).toContain(texto)
    }
    expect(hoja.text()).toContain('ES UNA DEMOSTRACIÓN. Los datos son inventados. No es una indicación médica.')
  })

  it('imprime al pulsar el botón, nunca sola, y permite volver', async () => {
    simularApi()
    const { pantalla } = await montarEn('/consulta/presion-arterial/hoja')
    expect(window.print).not.toHaveBeenCalled()

    await pantalla.get('.herramientas button').trigger('click')

    expect(window.print).toHaveBeenCalledTimes(1)
    expect(pantalla.get('.herramientas a').attributes('href')).toBe('/consulta/presion-arterial/recordar')
  })
})

describe('Hoja en celular', () => {
  it('cada dato lleva su nombre, para poder apilar la tabla sin desplazarse de lado', async () => {
    simularApi()
    const { pantalla } = await montarEn('/consulta/presion-arterial/hoja')
    const fila = pantalla.get('tbody tr')

    expect(fila.findAll('td').map((c) => c.attributes('data-etiqueta'))).toEqual(['Cuánto', 'A qué hora', 'Ya lo tomé'])
    // Los roles conservan la tabla para el lector de pantalla aunque se apile.
    expect(pantalla.get('table').attributes('role')).toBe('table')
    expect(fila.attributes('role')).toBe('row')
  })
})
