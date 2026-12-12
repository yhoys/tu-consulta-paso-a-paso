import { ref } from 'vue'

export const TAMANOS = [100, 125, 150, 175, 200]
const CLAVE = 'tamanoTexto'

export const tamano = ref(100)

/** El almacenamiento puede estar bloqueado (modo privado): la app sigue sin recordar. */
function leerGuardado(): number {
  try {
    const guardado = Number(localStorage.getItem(CLAVE))
    return TAMANOS.includes(guardado) ? guardado : 100
  } catch {
    return 100
  }
}

function aplicar(nuevo: number) {
  tamano.value = nuevo
  document.documentElement.style.fontSize = `${nuevo}%`
}

export const aplicarTamanoGuardado = () => aplicar(leerGuardado())

export function cambiarTamano(direccion: 1 | -1) {
  const posicion = TAMANOS.indexOf(tamano.value) + direccion
  const nuevo = TAMANOS[Math.max(0, Math.min(TAMANOS.length - 1, posicion))]
  aplicar(nuevo)
  try {
    localStorage.setItem(CLAVE, String(nuevo))
  } catch {
    // Sin almacenamiento: el tamaño vale solo para esta visita.
  }
}
