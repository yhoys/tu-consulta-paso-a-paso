import { mount, RouterLinkStub } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import Cargando from './Cargando.vue'

describe('Cargando', () => {
  it('anuncia la espera, oculta los esqueletos al lector y permite cancelar', () => {
    const carga = mount(Cargando, { global: { stubs: { RouterLink: RouterLinkStub } } })

    expect(carga.get('[role="status"] h1').text()).toBe('Estamos preparando su resumen')
    expect(carga.get('[role="status"]').text()).toContain('Tarda unos segundos. No necesita hacer nada.')
    expect(carga.findAll('.tarjeta[aria-hidden="true"]')).toHaveLength(3)
    expect(carga.getComponent(RouterLinkStub).props('to')).toBe('/')
    expect(carga.text()).toContain('Cancelar')
  })
})
