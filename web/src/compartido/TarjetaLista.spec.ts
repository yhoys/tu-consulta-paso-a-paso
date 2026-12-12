import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import TarjetaLista from './TarjetaLista.vue'

describe('TarjetaLista', () => {
  it('muestra el título y cada elemento', () => {
    const tarjeta = mount(TarjetaLista, { props: { titulo: 'Mis cuidados', elementos: ['Uno.', 'Dos.'] } })
    expect(tarjeta.get('h2').text()).toBe('Mis cuidados')
    expect(tarjeta.findAll('li').map((l) => l.text())).toEqual(['Uno.', 'Dos.'])
  })
})
