import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import { consultas } from '../../pruebas/montar'
import TarjetaMedicamento from './TarjetaMedicamento.vue'

describe('TarjetaMedicamento', () => {
  it('copia el medicamento tal como llega', () => {
    const tarjeta = mount(TarjetaMedicamento, { props: { medicamento: consultas.presion.medicamentos[0] } })

    expect(tarjeta.get('h2').text()).toBe('Losartán 50 mg')
    expect(tarjeta.text()).toContain('Baja la presión.')
    expect(tarjeta.findAll('dt').map((d) => d.text())).toEqual(['Cuánto', 'A qué hora', 'Cada cuánto'])
    expect(tarjeta.findAll('dd').map((d) => d.text())).toEqual(['1 tableta', '8:00 de la mañana', 'Todos los días'])
  })
})
