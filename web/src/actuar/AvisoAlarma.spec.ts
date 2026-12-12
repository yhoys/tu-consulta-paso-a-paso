import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import AvisoAlarma from './AvisoAlarma.vue'

describe('AvisoAlarma', () => {
  it('lleva icono, encabezado con palabras y el detalle', () => {
    const aviso = mount(AvisoAlarma, { props: { alarma: { titulo: 'Labios morados', detalle: 'O las uñas.' } } })
    expect(aviso.find('svg').exists()).toBe(true)
    expect(aviso.get('.alarma__encabezado').text()).toBe('Señal de alarma')
    expect(aviso.get('strong').text()).toBe('Labios morados')
    expect(aviso.get('p').text()).toBe('O las uñas.')
  })
})
