import { mount } from '@vue/test-utils'
import { describe, expect, it, vi } from 'vitest'
import TarjetaLista from './TarjetaLista.vue'

describe('TarjetaLista', () => {
  it('muestra el título y cada elemento', () => {
    const tarjeta = mount(TarjetaLista, { props: { titulo: 'Sus cuidados', elementos: ['Uno.', 'Dos.'] } })
    expect(tarjeta.get('h2').text()).toBe('Sus cuidados')
    expect(tarjeta.findAll('li').map((l) => l.text())).toEqual(['Uno.', 'Dos.'])
  })

  it('admite textos repetidos', async () => {
    const avisos = vi.spyOn(console, 'warn')
    const tarjeta = mount(TarjetaLista, { props: { titulo: 'T', elementos: ['X.', 'A.', 'A.', 'Y.'] } })

    await tarjeta.setProps({ elementos: ['Y.', 'A.', 'A.', 'X.'] })

    expect(tarjeta.findAll('li').map((l) => l.text())).toEqual(['Y.', 'A.', 'A.', 'X.'])
    expect(avisos.mock.calls.flat().join(' ')).not.toContain('Duplicate keys')
  })
})
