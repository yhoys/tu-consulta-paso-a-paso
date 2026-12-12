import { flushPromises } from '@vue/test-utils'
import { describe, expect, it, vi } from 'vitest'
import { effectScope } from 'vue'
import { crearAudioFalso, crearVozFalsa } from '../../../pruebas/dobles'
import { useAudio } from './useAudio'

function preparar(url: string | null, texto = 'Su presión está alta. Hoy marcó 150/95.') {
  const voz = crearVozFalsa()
  const audios = crearAudioFalso()
  const ambito = effectScope()
  const audio = ambito.run(() => useAudio(url, texto))!
  return { voz, audios, ambito, ...audio }
}

const dicho = (voz: ReturnType<typeof crearVozFalsa>) => voz.speak.mock.calls.map(([e]) => e.text).join(' ')

describe('useAudio', () => {
  it('no suena nada hasta que la persona lo pide', () => {
    const { voz, audios, estado } = preparar('/audios/a.mp3')
    expect(audios).toHaveLength(0)
    expect(voz.speak).not.toHaveBeenCalled()
    expect(estado.value).toBe('detenido')
  })

  it('con url reproduce el audio, lo pausa y lo reanuda', () => {
    const { voz, audios, alternar, estado } = preparar('/audios/a.mp3')

    alternar()
    expect(audios[0].url).toBe('/audios/a.mp3')
    expect(audios[0].play).toHaveBeenCalledTimes(1)
    expect(estado.value).toBe('sonando')

    alternar()
    expect(audios[0].pause).toHaveBeenCalled()
    expect(estado.value).toBe('pausado')

    alternar()
    expect(audios[0].play).toHaveBeenCalledTimes(2)
    expect(voz.speak).not.toHaveBeenCalled()
  })

  it('al terminar vuelve a detenido y repetir empieza de nuevo', () => {
    const { audios, alternar, repetir, estado } = preparar('/audios/a.mp3')
    alternar()
    audios[0].onended!()
    expect(estado.value).toBe('detenido')

    repetir()
    expect(audios).toHaveLength(2)
    expect(estado.value).toBe('sonando')
  })

  it('sin url usa la voz del navegador en es-CO', () => {
    const { voz, audios, alternar, estado } = preparar(null)

    alternar()

    expect(audios).toHaveLength(0)
    expect(dicho(voz)).toBe('Su presión está alta. Hoy marcó 150/95.')
    expect(voz.speak.mock.calls[0][0]).toMatchObject({ lang: 'es-CO', rate: 0.9 })
    expect(estado.value).toBe('sonando')

    voz.speak.mock.lastCall![0].onend!()
    expect(estado.value).toBe('detenido')
  })

  it('con la voz del navegador se puede pausar y reanudar', () => {
    const { voz, alternar, estado } = preparar(null)
    alternar()
    alternar()
    expect(voz.pause).toHaveBeenCalled()
    expect(estado.value).toBe('pausado')
    alternar()
    expect(voz.resume).toHaveBeenCalled()
    expect(estado.value).toBe('sonando')
  })

  it('si el audio no se puede reproducir usa la voz, una sola vez', async () => {
    const voz = crearVozFalsa()
    const audios = crearAudioFalso({ falla: true })
    const { alternar, estado } = effectScope().run(() => useAudio('/audios/a.mp3', 'Hola.'))!

    alternar()
    audios[0].onerror!()
    await flushPromises()

    expect(voz.speak).toHaveBeenCalledTimes(1)
    expect(estado.value).toBe('sonando')
  })

  it('avisa cuando no hay forma de leer en voz alta', () => {
    const { alternar, estado } = preparar(null)
    vi.stubGlobal('speechSynthesis', undefined)
    alternar()
    expect(estado.value).toBe('sin-voz')
  })

  it('se calla al salir de la pantalla', () => {
    const { audios, alternar, ambito } = preparar('/audios/a.mp3')
    alternar()
    ambito.stop()
    expect(audios[0].pause).toHaveBeenCalled()
  })

  it('se calla al abandonar la página', () => {
    const { voz, alternar, estado } = preparar(null)
    alternar()
    voz.cancel.mockClear()
    window.dispatchEvent(new Event('pagehide'))
    expect(voz.cancel).toHaveBeenCalled()
    expect(estado.value).toBe('detenido')
  })
})

describe('useAudio con una voz que quedó en pausa', () => {
  it('la reanuda después de cancelar y antes de hablar, para que no quede muda', () => {
    const { voz, alternar } = preparar(null, 'Hola.')

    alternar()

    const orden = (espia: { mock: { invocationCallOrder: number[] } }) => espia.mock.invocationCallOrder[0]
    expect(voz.resume).toHaveBeenCalledTimes(1)
    expect(orden(voz.cancel)).toBeLessThan(orden(voz.resume))
    expect(orden(voz.resume)).toBeLessThan(orden(voz.speak))
  })
})
