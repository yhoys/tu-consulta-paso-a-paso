import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import { consultas } from '../../pruebas/montar'
import TarjetaCita from './TarjetaCita.vue'

describe('TarjetaCita', () => {
  it('muestra fecha, hora y motivo como llegan', () => {
    const tarjeta = mount(TarjetaCita, { props: { cita: consultas.presion.cita! } })
    expect(tarjeta.get('h2').text()).toBe('Próxima cita')
    expect(tarjeta.get('.frase').text()).toBe('Martes 12 de enero de 2027')
    expect(tarjeta.text()).toContain('9:30 de la mañana · Control de presión')
  })
})
