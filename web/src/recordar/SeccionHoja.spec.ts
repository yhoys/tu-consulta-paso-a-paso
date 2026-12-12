import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import SeccionHoja from './SeccionHoja.vue'

describe('SeccionHoja', () => {
  it('muestra el título con su lista o con el contenido que reciba', () => {
    const lista = mount(SeccionHoja, { props: { titulo: 'Mis cuidados', elementos: ['Uno.'] } })
    const libre = mount(SeccionHoja, { props: { titulo: 'Próxima cita' }, slots: { default: '<p>Martes</p>' } })

    expect(lista.get('h2').text()).toBe('Mis cuidados')
    expect(lista.get('li').text()).toBe('Uno.')
    expect(libre.get('p').text()).toBe('Martes')
    expect(libre.find('ul').exists()).toBe(false)
  })
})
