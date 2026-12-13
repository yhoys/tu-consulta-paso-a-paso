/** El documento de cada consulta tal como viene: sin expandir abreviaturas ni reescribir nada. */
import diabetes from '../../../backend/src/datos/diabetes-tipo-2.json'
import infeccion from '../../../backend/src/datos/infeccion-respiratoria.json'
import presion from '../../../backend/src/datos/presion-arterial.json'
import type { Alarma } from '../compartido/tipos'

interface Recurso {
  resourceType: string
  name?: { text: string }[]
  edad?: number
  code?: { text: string }
  valueString?: string
  medicationCodeableConcept?: { text: string }
  reasonCode?: { text: string }[]
  dosageInstruction?: { doseText: string; timingText: string; frequencyText: string }[]
  activity?: { detail: { kind: string; description: string } }[]
  title?: string
  alarmas?: Alarma[]
  preguntas?: string[]
  start?: string
  description?: string
}

interface Bundle {
  id: string
  entry: { resource: Recurso }[]
}

const DOCUMENTOS: Bundle[] = [presion, diabetes, infeccion]

function organizar({ entry }: Bundle) {
  const de = (tipo: string) => entry.map((e) => e.resource).filter((r) => r.resourceType === tipo)
  const planes = de('CarePlan')
  const actividades = (clase: string) =>
    planes.flatMap((p) => p.activity ?? []).filter((a) => a.detail.kind === clase).map((a) => a.detail.description)

  return {
    pacientes: de('Patient').map((p) => `${p.name?.[0]?.text}, ${p.edad} años`),
    diagnosticos: de('Condition').map((c) => c.code?.text ?? ''),
    observaciones: de('Observation').map((o) => `${o.code?.text}: ${o.valueString}`),
    medicamentos: de('MedicationRequest').map((m) => ({
      nombre: m.medicationCodeableConcept?.text,
      indicacion: m.reasonCode?.[0]?.text,
      dosis: m.dosageInstruction?.[0]?.doseText,
      horario: m.dosageInstruction?.[0]?.timingText,
      frecuencia: m.dosageInstruction?.[0]?.frequencyText,
    })),
    planes: planes.map((p) => p.title ?? ''),
    cuidados: actividades('cuidado'),
    examenes: actividades('examen'),
    alarmas: planes.flatMap((p) => p.alarmas ?? []).map((a) => `${a.titulo}: ${a.detalle}`),
    preguntas: planes.flatMap((p) => p.preguntas ?? []),
    // De "2027-01-12T09:30:00-05:00" solo se quitan los segundos y la zona horaria.
    citas: de('Appointment').map((c) => `${c.start?.slice(0, 10)}, ${c.start?.slice(11, 16)}. ${c.description}`),
  }
}

export function documentoOriginal(id: string) {
  const bundle = DOCUMENTOS.find((d) => d.id === id)
  return bundle && organizar(bundle)
}
