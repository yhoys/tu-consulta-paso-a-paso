export const IDS_CONSULTA = ['presion-arterial', 'diabetes-tipo-2', 'infeccion-respiratoria'] as const

export type IdConsulta = (typeof IDS_CONSULTA)[number]

export const esIdValido = (id: string): id is IdConsulta => (IDS_CONSULTA as readonly string[]).includes(id)
