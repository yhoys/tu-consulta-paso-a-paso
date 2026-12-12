import { getCurrentScope, onScopeDispose, ref } from 'vue'

export type EstadoAudio = 'detenido' | 'sonando' | 'pausado' | 'sin-voz'

/**
 * Lee en voz alta: primero el audio grabado y, si falta o no carga, la voz del navegador.
 * Nunca empieza solo: solo suena con `alternar` o `repetir`.
 */
export function useAudio(url: string | null, texto: string) {
  const estado = ref<EstadoAudio>('detenido')
  let grabado: HTMLAudioElement | null = null
  let conVoz = false
  // Cada lectura tiene un turno: los avisos que lleguen de una lectura anterior se ignoran.
  let turno = 0

  function detener() {
    turno++
    grabado?.pause()
    grabado = null
    if (conVoz) window.speechSynthesis?.cancel()
    conVoz = false
    estado.value = 'detenido'
  }

  function hablar() {
    const voz = window.speechSynthesis
    if (!voz) {
      estado.value = 'sin-voz'
      return
    }
    grabado = null
    conVoz = true
    voz.cancel()
    // Si quedó en pausa, cancel() no la despierta y lo siguiente no sonaría.
    voz.resume()
    const mio = turno
    const terminar = () => {
      if (mio === turno) detener()
    }
    // Una frase por enunciado: algunos navegadores cortan los enunciados largos.
    const frases = texto.split(/(?<=[.?!])\s+/)
    frases.forEach((frase, posicion) => {
      const enunciado = new SpeechSynthesisUtterance(frase)
      enunciado.lang = 'es-CO'
      enunciado.rate = 0.9
      enunciado.onerror = terminar
      if (posicion === frases.length - 1) enunciado.onend = terminar
      voz.speak(enunciado)
    })
    estado.value = 'sonando'
  }

  function reproducir(direccion: string) {
    const audio = new Audio(direccion)
    const mio = turno
    const usarVoz = () => {
      if (mio !== turno || grabado !== audio) return
      audio.pause()
      if (estado.value === 'pausado') detener()
      else hablar()
    }
    grabado = audio
    audio.onended = () => {
      if (mio === turno) detener()
    }
    audio.onerror = usarVoz
    estado.value = 'sonando'
    seguir(audio, usarVoz)
  }

  function seguir(audio: HTMLAudioElement, alFallar: () => void) {
    audio.play().catch((error: Error) => {
      // Pausar antes de que cargue no es un fallo del audio.
      if (error.name !== 'AbortError') alFallar()
    })
  }

  function empezar() {
    detener()
    if (url) reproducir(url)
    else hablar()
  }

  function pausar() {
    if (grabado) grabado.pause()
    else window.speechSynthesis?.pause()
    estado.value = 'pausado'
  }

  function reanudar() {
    const audio = grabado
    estado.value = 'sonando'
    if (audio) seguir(audio, () => audio.onerror?.(new Event('error')))
    else window.speechSynthesis?.resume()
  }

  function alternar() {
    if (estado.value === 'sonando') pausar()
    else if (estado.value === 'pausado') reanudar()
    else empezar()
  }

  window.addEventListener('pagehide', detener)
  if (getCurrentScope()) {
    onScopeDispose(() => {
      window.removeEventListener('pagehide', detener)
      detener()
    })
  }

  return { alternar, repetir: empezar, estado }
}
