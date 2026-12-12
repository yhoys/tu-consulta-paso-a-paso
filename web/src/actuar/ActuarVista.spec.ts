import { describe, expect, it } from 'vitest'
import { consultas, montarEn, simularApi } from '../../pruebas/montar'

const RUTA = '/consulta/diabetes-tipo-2/actuar'
const siguiente = '.avance a:first-child'
const volver = '.avance a:last-child'
const titulos = (pantalla: Awaited<ReturnType<typeof montarEn>>['pantalla']) =>
  pantalla.findAll('.tarjeta h2').map((h) => h.text())

describe('Actuar', () => {
  it('muestra un medicamento por pantalla y avanza al segundo', async () => {
    simularApi(consultas.diabetes)
    const { pantalla, ir } = await montarEn(RUTA)
    expect(pantalla.text()).toContain('Medicamento 1 de 2')
    expect(titulos(pantalla)).toEqual(['Metformina 850 mg'])

    await ir(() => pantalla.get(siguiente).trigger('click'))

    expect(pantalla.text()).toContain('Medicamento 2 de 2')
    expect(pantalla.get('.medicamento h2').text()).toBe('Empagliflozina 10 mg')
    expect(document.activeElement).toBe(pantalla.get('h1').element)
  })

  it('recargar a mitad del recorrido mantiene el medicamento', async () => {
    simularApi(consultas.diabetes)
    const { pantalla } = await montarEn(`${RUTA}?m=2`)
    expect(pantalla.text()).toContain('Medicamento 2 de 2')
  })

  it('debajo del último medicamento van cuidados y exámenes, y luego las alarmas', async () => {
    simularApi(consultas.diabetes)
    const { pantalla, router, ir } = await montarEn(`${RUTA}?m=2`)

    expect(titulos(pantalla)).toEqual(['Empagliflozina 10 mg', 'Sus cuidados', 'Sus exámenes'])
    expect(pantalla.text()).toContain('Hemoglobina glicosilada')

    await ir(() => pantalla.get(siguiente).trigger('click'))
    expect(router.currentRoute.value.path).toBe('/consulta/diabetes-tipo-2/alarmas')
  })

  it('lee en voz alta lo mismo que se ve, como el audio grabado', async () => {
    simularApi(consultas.diabetes)
    const { pantalla } = await montarEn(`${RUTA}?m=2`)
    const texto = pantalla.getComponent({ name: 'ControlAudio' }).props('texto')

    const { cuidados, examenes } = consultas.diabetes
    for (const parte of ['Empagliflozina 10 mg', 'Sus cuidados', ...cuidados, 'Sus exámenes', ...examenes]) {
      expect(texto).toContain(parte)
    }
  })

  it('con un solo medicamento todo está en una pantalla, sin título de lo que no hay', async () => {
    simularApi()
    const { pantalla } = await montarEn('/consulta/presion-arterial/actuar')
    expect(pantalla.text()).toContain('Medicamento 1 de 1')
    expect(titulos(pantalla)).toEqual(['Losartán 50 mg', 'Sus cuidados'])
  })

  it('Volver retrocede de uno en uno hasta Entender', async () => {
    simularApi(consultas.diabetes)
    const { pantalla, router, ir } = await montarEn(`${RUTA}?m=2`)

    await ir(() => pantalla.get(volver).trigger('click'))
    expect(pantalla.text()).toContain('Medicamento 1 de 2')

    await ir(() => pantalla.get(volver).trigger('click'))
    expect(router.currentRoute.value.path).toBe('/consulta/diabetes-tipo-2/entender')
  })

  it('siempre ofrece ver las señales de alarma', async () => {
    simularApi()
    const { pantalla } = await montarEn('/consulta/presion-arterial/actuar')
    expect(pantalla.get('a.accion-principal').text()).toBe('Ver señales de alarma')
    expect(pantalla.get('a.accion-principal').attributes('href')).toBe('/consulta/presion-arterial/alarmas')
  })

  it('usa el audio del medicamento que se ve', async () => {
    const consulta = structuredClone(consultas.diabetes)
    consulta.audios.actuar = ['/audios/uno.mp3', '/audios/dos.mp3']
    simularApi(consulta)
    const { pantalla } = await montarEn(`${RUTA}?m=2`)
    expect(pantalla.getComponent({ name: 'ControlAudio' }).props('url')).toBe('/audios/dos.mp3')
  })
})
