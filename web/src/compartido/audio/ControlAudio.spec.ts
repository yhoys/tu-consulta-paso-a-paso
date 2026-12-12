import { mount } from '@vue/test-utils'
import { describe, expect, it, vi } from 'vitest'
import { crearVozFalsa } from '../../../pruebas/dobles'
import ControlAudio from './ControlAudio.vue'

describe('ControlAudio', () => {
  it('ofrece Escuchar y Repetir sin sonar solo, y cambia a Pausar', async () => {
    const voz = crearVozFalsa()
    const control = mount(ControlAudio, { props: { url: null, texto: 'Hola.' } })

    expect(control.get('[role="group"]').attributes('aria-label')).toBe('Lectura en voz alta')
    expect(control.findAll('button').map((b) => b.text())).toEqual(['Escuchar', 'Repetir'])
    expect(voz.speak).not.toHaveBeenCalled()

    await control.get('button').trigger('click')
    expect(control.get('button').text()).toBe('Pausar')

    await control.findAll('button')[1].trigger('click')
    expect(voz.speak).toHaveBeenCalledTimes(2)
  })

  it('dice cuando el navegador no puede leer en voz alta', async () => {
    vi.stubGlobal('speechSynthesis', undefined)
    const control = mount(ControlAudio, { props: { url: null, texto: 'Hola.' } })
    await control.get('button').trigger('click')
    expect(control.get('[role="alert"]').text()).toBe('Este navegador no puede leer en voz alta.')
  })
})
