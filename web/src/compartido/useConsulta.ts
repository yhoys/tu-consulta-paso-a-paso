import { ref, shallowRef } from 'vue'
import { obtenerConsulta } from './api'
import type { Consulta } from './tipos'

/** Las consultas ya pedidas se guardan: pasar de un paso a otro no vuelve a la red. */
const guardadas = new Map<string, Consulta>()

export const olvidarConsultas = () => guardadas.clear()

export function useConsulta(id: string) {
  const consulta = shallowRef<Consulta | null>(guardadas.get(id) ?? null)
  const fallo = ref(false)

  async function cargar() {
    fallo.value = false
    try {
      const recibida = await obtenerConsulta(id)
      guardadas.set(id, recibida)
      consulta.value = recibida
    } catch {
      fallo.value = true
    }
  }

  if (!consulta.value) cargar()

  return { consulta, fallo, reintentar: cargar }
}
