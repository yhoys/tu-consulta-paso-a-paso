import { enableAutoUnmount } from '@vue/test-utils'
import { afterEach, beforeEach, vi } from 'vitest'
import { crearAudioFalso, crearVozFalsa } from './dobles'

enableAutoUnmount(afterEach)

beforeEach(() => {
  localStorage.clear()
  document.documentElement.style.fontSize = ''
  crearVozFalsa()
  crearAudioFalso()
  vi.stubGlobal('scrollTo', () => {})
  vi.stubGlobal('print', vi.fn())
})
