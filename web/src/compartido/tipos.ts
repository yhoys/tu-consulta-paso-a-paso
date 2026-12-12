export interface Medicamento {
  nombre: string
  paraQue: string
  cuanto: string
  hora: string
  frecuencia: string
}

export interface Alarma {
  titulo: string
  detalle: string
}

export interface Cita {
  fecha: string
  hora: string
  motivo: string
}

export interface Consulta {
  id: string
  titulo: string
  paciente: { nombre: string; edad: number }
  explicacion: string[]
  origen: 'bedrock' | 'manual'
  medicamentos: Medicamento[]
  cuidados: string[]
  examenes: string[]
  alarmas: Alarma[]
  cita: Cita | null
  preguntas: string[]
  audios: {
    entender: string | null
    actuar: (string | null)[]
    alarmas: string | null
    recordar: string | null
  }
}
