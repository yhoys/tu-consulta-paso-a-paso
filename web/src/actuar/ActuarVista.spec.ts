import { describe, expect, it } from 'vitest'
import { consultas, montarEn, simularApi } from '../../pruebas/montar'

const RUTA = '/consulta/presion-arterial/actuar'
const siguiente = '.avance a:first-child'
const volver = '.avance a:last-child'

describe('Actuar', () => {
  it('muestra un medicamento por pantalla y avanza al segundo', async () => {
    simularApi()
    const { pantalla, ir } = await montarEn(RUTA)
    expect(pantalla.text()).toContain('Medicamento 1 de 2')
    expect(pantalla.findAll('.medicamento')).toHaveLength(1)
    expect(pantalla.get('.medicamento h2').text()).toBe('Losartán 50 mg')

    await ir(() => pantalla.get(siguiente).trigger('click'))

    expect(pantalla.text()).toContain('Medicamento 2 de 2')
    expect(pantalla.get('.medicamento h2').text()).toBe('Amlodipino 5 mg')
    expect(document.activeElement).toBe(pantalla.get('h1').element)
  })

  it('recargar a mitad del recorrido mantiene el medicamento', async () => {
    simularApi()
    const { pantalla } = await montarEn(`${RUTA}?m=2`)
    expect(pantalla.text()).toContain('Medicamento 2 de 2')
  })

  it('después del último medicamento van cuidados y exámenes, y luego las alarmas', async () => {
    simularApi(consultas.diabetes)
    const { pantalla, router, ir } = await montarEn('/consulta/diabetes-tipo-2/actuar?m=2')

    await ir(() => pantalla.get(siguiente).trigger('click'))

    expect(pantalla.findAll('.tarjeta h2').map((h) => h.text())).toEqual(['Mis cuidados', 'Mis exámenes'])
    expect(pantalla.text()).toContain('Hemoglobina glicosilada.')
    expect(pantalla.text()).not.toContain('Medicamento')

    await ir(() => pantalla.get(siguiente).trigger('click'))
    expect(router.currentRoute.value.path).toBe('/consulta/diabetes-tipo-2/alarmas')
  })

  it('Volver retrocede de uno en uno hasta Entender', async () => {
    simularApi()
    const { pantalla, router, ir } = await montarEn(`${RUTA}?m=2`)

    await ir(() => pantalla.get(volver).trigger('click'))
    expect(pantalla.text()).toContain('Medicamento 1 de 2')

    await ir(() => pantalla.get(volver).trigger('click'))
    expect(router.currentRoute.value.path).toBe('/consulta/presion-arterial/entender')
  })

  it('siempre ofrece ver las señales de alarma', async () => {
    simularApi()
    const { pantalla } = await montarEn(RUTA)
    expect(pantalla.get('a.accion-principal').text()).toBe('Ver señales de alarma')
    expect(pantalla.get('a.accion-principal').attributes('href')).toBe('/consulta/presion-arterial/alarmas')
  })

  it('usa el audio del medicamento que se ve', async () => {
    const consulta = structuredClone(consultas.presion)
    consulta.audios.actuar = ['/audios/uno.mp3', '/audios/dos.mp3']
    simularApi(consulta)
    const { pantalla } = await montarEn(`${RUTA}?m=2`)
    expect(pantalla.getComponent({ name: 'ControlAudio' }).props('url')).toBe('/audios/dos.mp3')
  })
})
