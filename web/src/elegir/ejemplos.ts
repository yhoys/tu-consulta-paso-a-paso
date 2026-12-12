import type { IdConsulta } from '../compartido/consultasValidas'

/** Textos de `pantallas/elegir.html`. Son fijos: elegir no pide nada a la red. */
export const EJEMPLOS: { id: IdConsulta; titulo: string; resumen: string }[] = [
  { id: 'presion-arterial', titulo: 'Control de presión arterial', resumen: 'Rosa, 68 años. Revisión de su presión.' },
  { id: 'diabetes-tipo-2', titulo: 'Diabetes tipo 2', resumen: 'Julián, 59 años. Azúcar en la sangre.' },
  { id: 'infeccion-respiratoria', titulo: 'Infección respiratoria', resumen: 'Elena, 74 años. Tos y fiebre.' },
]
