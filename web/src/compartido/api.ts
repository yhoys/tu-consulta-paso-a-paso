import { esIdValido } from './consultasValidas'
import type { Consulta } from './tipos'

export class ConsultaNoDisponible extends Error {
  constructor(motivo?: unknown) {
    super('La consulta no está disponible', { cause: motivo })
    this.name = 'ConsultaNoDisponible'
  }
}

/** La API responde 404 mientras la consulta no esté aprobada: no es un fallo de conexión. */
export class ConsultaSinPublicar extends ConsultaNoDisponible {}

const ESPERA_MAXIMA_MS = 15_000
const LISTAS = ['explicacion', 'medicamentos', 'cuidados', 'examenes', 'alarmas', 'preguntas'] as const

/** Comprobación mínima: evita pintar una pantalla médica con datos incompletos. */
function esConsulta(dato: unknown, id: string): dato is Consulta {
  const consulta = dato as Partial<Consulta> | null
  return (
    consulta?.id === id &&
    typeof consulta.paciente?.nombre === 'string' &&
    Array.isArray(consulta.audios?.actuar) &&
    LISTAS.every((lista) => Array.isArray(consulta[lista]))
  )
}

export async function obtenerConsulta(id: string): Promise<Consulta> {
  if (!esIdValido(id)) throw new ConsultaNoDisponible()
  try {
    const respuesta = await fetch(`/api/consultas/${encodeURIComponent(id)}`, {
      signal: AbortSignal.timeout(ESPERA_MAXIMA_MS),
    })
    if (respuesta.status === 404) throw new ConsultaSinPublicar(respuesta.status)
    if (!respuesta.ok) throw new ConsultaNoDisponible(respuesta.status)
    const dato: unknown = await respuesta.json()
    if (!esConsulta(dato, id)) throw new ConsultaNoDisponible('respuesta incompleta')
    return dato
  } catch (error) {
    throw error instanceof ConsultaNoDisponible ? error : new ConsultaNoDisponible(error)
  }
}
