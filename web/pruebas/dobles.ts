/** Dobles de las API del navegador que jsdom no tiene. */
import { vi } from 'vitest'

export interface EnunciadoFalso {
  text: string
  lang: string
  rate: number
  onend: (() => void) | null
  onerror: (() => void) | null
}

export function crearVozFalsa() {
  const voz = { speak: vi.fn<(e: EnunciadoFalso) => void>(), cancel: vi.fn(), pause: vi.fn(), resume: vi.fn() }
  class Enunciado implements EnunciadoFalso {
    lang = ''
    rate = 1
    onend: (() => void) | null = null
    onerror: (() => void) | null = null
    text: string
    constructor(text: string) {
      this.text = text
    }
  }
  vi.stubGlobal('speechSynthesis', voz)
  vi.stubGlobal('SpeechSynthesisUtterance', Enunciado)
  return voz
}

export function crearAudioFalso(opciones: { falla?: boolean } = {}) {
  const creados: AudioFalso[] = []
  class AudioFalso {
    onended: (() => void) | null = null
    onerror: (() => void) | null = null
    currentTime = 0
    play = vi.fn(() => (opciones.falla ? Promise.reject(new Error('no carga')) : Promise.resolve()))
    pause = vi.fn()
    url: string
    constructor(url: string) {
      this.url = url
      creados.push(this)
    }
  }
  vi.stubGlobal('Audio', AudioFalso)
  return creados
}
