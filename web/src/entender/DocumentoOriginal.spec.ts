import { describe, expect, it } from 'vitest'
import { consultas, montarEn, simularApi } from '../../pruebas/montar'

async function abrirEntender(consulta = consultas.presion) {
  simularApi(consulta)
  const { pantalla } = await montarEn(`/consulta/${consulta.id}/entender`)
  return pantalla
}

describe('Ver el documento original', () => {
  it('está cerrado por defecto', async () => {
    const pantalla = await abrirEntender()
    const desplegable = pantalla.get('details')

    expect((desplegable.element as HTMLDetailsElement).open).toBe(false)
    expect(desplegable.get('summary').text()).toContain('Ver el documento original')
  })

  it('avisa que es un ejemplo inventado', async () => {
    const pantalla = await abrirEntender()

    expect(pantalla.get('details h2').text()).toBe('Documento original: es un ejemplo inventado')
  })

  it.each([
    {
      consulta: consultas.presion,
      secciones: {
        Paciente: ['Rosa, 68 años'],
        Diagnóstico: ['HTA'],
        Observaciones: ['Presión de hoy: 150/95', 'Meta de presión: por debajo de 130/80', 'Señales de urgencia hoy: ninguna'],
        Plan: ['Control de presión arterial'],
        Cuidados: ['Comer con menos sal.', 'Caminar 30 minutos, 5 días a la semana.', 'Medir la presión cada mañana y anotarla.'],
        'Señales de alarma': [
          'Dolor en el pecho: Presión o ardor que no se quita.',
          'Le cuesta respirar: Aun estando en reposo.',
          'Dolor de cabeza muy fuerte: Que empieza de repente.',
          'No puede hablar o mover un lado: De la cara, el brazo o la pierna.',
        ],
        Preguntas: ['¿Puedo tomar las pastillas con comida?', '¿Cada cuánto me mido la presión?', '¿Qué hago si olvido una dosis?'],
        Cita: ['2027-01-12, 09:30. Control de presión'],
      },
      medicamentos: [
        ['Losartán 50 mg', { Indicación: 'Baja la presión.', Dosis: '1 tab', Horario: '8:00 de la mañana', Frecuencia: 'Todos los días' }],
      ],
    },
    {
      consulta: consultas.diabetes,
      secciones: {
        Paciente: ['Julián, 59 años'],
        Diagnóstico: ['DM2'],
        Observaciones: ['Azúcar en la sangre: más alta de lo normal', 'Señales de urgencia hoy: ninguna'],
        Plan: ['Diabetes tipo 2'],
        Cuidados: ['Cambiar las bebidas dulces por agua.', 'Caminar todos los días.', 'Revisar sus pies cada noche.'],
        Exámenes: ['Hemoglobina glicosilada (examen de sangre).', 'Perfil de grasas (examen de sangre).'],
        'Señales de alarma': [
          'Confusión o desmayo: No sabe dónde está o no despierta bien.',
          'Sudor frío con temblor: Puede ser el azúcar muy baja.',
          'Respiración rápida y profunda: Aun estando en reposo.',
        ],
        Preguntas: ['¿Cuándo me hago los exámenes?', '¿Qué hago si olvido una pastilla?', '¿Qué alimentos debo cuidar?'],
        Cita: ['2027-01-19, 10:00. Control de azúcar y revisión de exámenes'],
      },
      medicamentos: [
        ['Metformina 850 mg', {
          Indicación: 'Ayuda a bajar el azúcar en la sangre.', Dosis: '1 tab',
          Horario: 'Con el desayuno y con la comida de la noche', Frecuencia: 'c/12h VO, con comida',
        }],
        ['Empagliflozina 10 mg', {
          Indicación: 'Ayuda a sacar azúcar por la orina.', Dosis: '1 tab', Horario: 'En la mañana', Frecuencia: 'Todos los días VO',
        }],
      ],
    },
    {
      consulta: consultas.infeccion,
      secciones: {
        Paciente: ['Elena, 74 años'],
        Diagnóstico: ['IRA'],
        Observaciones: ['Síntomas: tos y fiebre', 'Señales de urgencia hoy: ninguna'],
        Plan: ['Infección respiratoria'],
        Cuidados: ['Tomar líquidos con frecuencia.', 'Descansar en casa.', 'Lavarse las manos y cubrirse al toser.'],
        'Señales de alarma': [
          'Le cuesta respirar: Respira rápido o se ahoga.',
          'Fiebre que no baja: Sigue aun después de tratarla.',
          'Labios morados: O la punta de los dedos morada.',
          'Confusión: Está desorientada o muy dormida.',
        ],
        Preguntas: [
          '¿Cuándo puedo volver a mis actividades?', '¿Qué hago si la tos no se quita?',
          '¿Debo seguir el antibiótico si ya me siento bien?',
        ],
        Cita: ['2026-12-22, 08:00. Control de la infección'],
      },
      medicamentos: [
        ['Amoxicilina 500 mg', {
          Indicación: 'Combate la infección.', Dosis: '1 cápsula',
          Horario: '6:00 de la mañana, 2:00 de la tarde y 10:00 de la noche', Frecuencia: 'c/8h VO por 7 días',
        }],
        ['Acetaminofén 500 mg', {
          Indicación: 'Baja la fiebre.', Dosis: '1 tab', Horario: 'Solo si tiene fiebre', Frecuencia: 'c/6h VO, máximo 3 días',
        }],
      ],
    },
  ])('copia el documento de $consulta.id dato por dato, sin expandir abreviaturas', async ({ consulta, secciones, medicamentos }) => {
    const pantalla = await abrirEntender(consulta)

    const listas = pantalla.findAll('details ul').map((ul) => [
      ul.element.previousElementSibling!.textContent,
      ul.findAll('li').map((li) => li.text()),
    ])
    expect(Object.fromEntries(listas)).toEqual(secciones)

    const tomas = pantalla.findAll('details .medicamento').map((m) => [
      m.get('p').text(),
      Object.fromEntries(m.findAll('dl div').map((d) => [d.get('dt').text(), d.get('dd').text()])),
    ])
    expect(tomas).toEqual(medicamentos)
  })

  it('sigue el orden del documento', async () => {
    const pantalla = await abrirEntender(consultas.diabetes)

    expect(pantalla.findAll('details h3').map((h) => h.text())).toEqual([
      'Paciente', 'Diagnóstico', 'Observaciones', 'Medicamentos', 'Plan', 'Cuidados', 'Exámenes',
      'Señales de alarma', 'Preguntas', 'Cita',
    ])
  })

  it('no titula lo que el documento no trae', async () => {
    const pantalla = await abrirEntender()

    expect(pantalla.findAll('details h3').map((h) => h.text())).not.toContain('Exámenes')
  })

  it('no se imprime ni cambia lo que lee el audio', async () => {
    const pantalla = await abrirEntender()

    expect(pantalla.get('details').element.parentElement!.classList).toContain('print:hidden')
    expect(pantalla.getComponent({ name: 'ControlAudio' }).props('texto')).not.toContain('HTA')
  })
})
