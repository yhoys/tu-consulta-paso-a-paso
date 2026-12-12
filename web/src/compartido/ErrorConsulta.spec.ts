import { mount, RouterLinkStub } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import ErrorConsulta from './ErrorConsulta.vue'

describe('ErrorConsulta', () => {
  it('avisa del fallo, permite reintentar y volver al inicio', async () => {
    const error = mount(ErrorConsulta, { global: { stubs: { RouterLink: RouterLinkStub } } })

    expect(error.get('h1').text()).toBe('Algo salió mal')
    expect(error.get('[role="alert"]').text()).toContain('No pudimos mostrar esta consulta. Sus datos no se han perdido.')
    expect(error.getComponent(RouterLinkStub).props('to')).toBe('/')

    await error.get('button').trigger('click')

    expect(error.get('button').text()).toBe('Intentar otra vez')
    expect(error.emitted('reintentar')).toHaveLength(1)
  })
})
