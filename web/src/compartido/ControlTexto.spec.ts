import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import ControlTexto from './ControlTexto.vue'
import { aplicarTamanoGuardado } from './tamanoTexto'

const botones = () => {
  const control = mount(ControlTexto)
  const reducir = control.get('[aria-label="Reducir el texto"]')
  const agrandar = control.get('[aria-label="Agrandar el texto"]')
  return { control, reducir, agrandar }
}

describe('ControlTexto', () => {
  it('va de 100 a 200 de 25 en 25 y se detiene en los extremos', async () => {
    aplicarTamanoGuardado()
    const { control, reducir, agrandar } = botones()
    expect(control.text()).toContain('100 %')
    expect(reducir.attributes('aria-disabled')).toBe('true')

    for (const valor of [125, 150, 175, 200]) {
      await agrandar.trigger('click')
      expect(control.text()).toContain(`${valor} %`)
      expect(document.documentElement.style.fontSize).toBe(`${valor}%`)
    }
    expect(agrandar.attributes('aria-disabled')).toBe('true')
    expect(reducir.attributes('aria-disabled')).toBe('false')
  })

  it('al llegar al límite el botón no pierde el foco ni se pasa', async () => {
    localStorage.setItem('tamanoTexto', '175')
    aplicarTamanoGuardado()
    const control = mount(ControlTexto, { attachTo: document.body })
    const agrandar = control.get<HTMLButtonElement>('[aria-label="Agrandar el texto"]')
    agrandar.element.focus()

    await agrandar.trigger('click')
    await agrandar.trigger('click')

    expect(agrandar.element.disabled).toBe(false)
    expect(document.activeElement).toBe(agrandar.element)
    expect(agrandar.classes()).toContain('es-deshabilitado')
    expect(control.text()).toContain('200 %')
  })

  it('recuerda el tamaño elegido', async () => {
    aplicarTamanoGuardado()
    await botones().agrandar.trigger('click')
    document.documentElement.style.fontSize = ''

    aplicarTamanoGuardado()

    expect(document.documentElement.style.fontSize).toBe('125%')
    expect(botones().control.text()).toContain('125 %')
  })

  it('ignora un valor guardado que no es válido', () => {
    localStorage.setItem('tamanoTexto', '9000')
    aplicarTamanoGuardado()
    expect(document.documentElement.style.fontSize).toBe('100%')
  })
})
