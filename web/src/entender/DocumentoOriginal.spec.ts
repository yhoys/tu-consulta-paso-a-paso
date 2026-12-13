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
      esperado: ['Rosa, 68 años', 'HTA', 'Presión de hoy: 150/95', 'Losartán 50 mg', '1 tab', 'Comer con menos sal.',
        'Dolor en el pecho', '2027-01-12, 09:30', 'Control de presión'],
      ajeno: ['DM2', 'IRA'],
    },
    {
      consulta: consultas.diabetes,
      esperado: ['Julián, 59 años', 'DM2', 'Metformina 850 mg', 'Empagliflozina 10 mg', 'c/12h VO, con comida',
        'Todos los días VO', 'Hemoglobina glicosilada (examen de sangre).', '2027-01-19, 10:00'],
      ajeno: ['HTA', 'IRA'],
    },
    {
      consulta: consultas.infeccion,
      esperado: ['Elena, 74 años', 'IRA', '1 cápsula', 'c/8h VO por 7 días', 'c/6h VO, máximo 3 días',
        'Combate la infección.', 'Labios morados', '2026-12-22, 08:00'],
      ajeno: ['HTA', 'DM2'],
    },
  ])('muestra solo el documento de $consulta.id, sin expandir abreviaturas', async ({ consulta, esperado, ajeno }) => {
    const pantalla = await abrirEntender(consulta)
    const texto = pantalla.get('details').text()

    for (const parte of esperado) expect(texto).toContain(parte)
    for (const parte of [...ajeno, 'tableta', 'vía oral', 'resourceType']) expect(texto).not.toContain(parte)
  })

  it('sigue el orden del documento', async () => {
    const pantalla = await abrirEntender(consultas.diabetes)

    expect(pantalla.findAll('details h3').map((h) => h.text())).toEqual([
      'Paciente', 'Diagnóstico', 'Observaciones', 'Medicamentos', 'Cuidados', 'Exámenes', 'Señales de alarma',
      'Preguntas', 'Cita',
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
