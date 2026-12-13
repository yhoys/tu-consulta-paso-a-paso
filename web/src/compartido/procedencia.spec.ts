import { describe, expect, it } from 'vitest'
import { consultas, montarEn, simularApi } from '../../pruebas/montar'
import type { Consulta } from './tipos'

const CON_IA = 'Explicado con IA y revisado por una persona'
const SIN_IA = 'Escrito y revisado por una persona'
const COPIADO = 'Copiado de su documento'

async function abrir(paso: string, origen: Consulta['origen'] = 'manual') {
  const consulta: Consulta = { ...structuredClone(consultas.presion), origen }
  simularApi(consulta)
  const { pantalla } = await montarEn(`/consulta/presion-arterial/${paso}`)
  return pantalla
}

const parrafos = (pantalla: Awaited<ReturnType<typeof abrir>>) => pantalla.findAll('main p').map((p) => p.text())

describe('Procedencia del texto', () => {
  it('una explicación de Bedrock dice que la hizo la IA y la revisó una persona', async () => {
    const pantalla = await abrir('entender', 'bedrock')

    expect(parrafos(pantalla)).toContain(CON_IA)
    expect(pantalla.text()).not.toContain(SIN_IA)
  })

  it('una explicación manual no menciona la IA', async () => {
    const pantalla = await abrir('entender', 'manual')

    expect(parrafos(pantalla)).toContain(SIN_IA)
    expect(pantalla.text()).not.toContain(CON_IA)
  })

  it('con un origen desconocido no afirma nada', async () => {
    const pantalla = await abrir('entender', 'otro' as Consulta['origen'])

    expect(pantalla.text()).not.toContain('revisado por una persona')
    expect(parrafos(pantalla)).not.toContain('')
  })

  it.each([
    { medicamento: 1, tarjetas: ['Metformina 850 mg'] },
    { medicamento: 2, tarjetas: ['Empagliflozina 10 mg', 'Sus cuidados', 'Sus exámenes'] },
  ])('en el medicamento $medicamento cada tarjeta copiada lleva su etiqueta encima', async ({ medicamento, tarjetas }) => {
    simularApi(consultas.diabetes)
    const { pantalla } = await montarEn(`/consulta/diabetes-tipo-2/actuar?m=${medicamento}`)

    const etiquetadas = pantalla.findAll('main .tarjeta').map((tarjeta) => [
      tarjeta.get('h2').text(),
      tarjeta.element.previousElementSibling?.textContent,
    ])
    expect(etiquetadas).toEqual(tarjetas.map((titulo) => [titulo, COPIADO]))
  })

  it.each(['actuar', 'alarmas'])('en %s avisa que está copiado del documento', async (paso) => {
    const pantalla = await abrir(paso)

    expect(parrafos(pantalla)).toContain(COPIADO)
  })

  it.each(['entender', 'actuar', 'alarmas'])('en %s la etiqueta se lee con lector de pantalla y no por el audio', async (paso) => {
    const pantalla = await abrir(paso, 'bedrock')
    const etiqueta = pantalla.findAll('main p').find((p) => [CON_IA, COPIADO].includes(p.text()))!

    expect(etiqueta.element.closest('[aria-hidden="true"]')).toBeNull()
    const leido = pantalla.getComponent({ name: 'ControlAudio' }).props('texto')
    for (const texto of [CON_IA, SIN_IA, COPIADO]) expect(leido).not.toContain(texto)
  })

  it('la hoja impresa no cambia', async () => {
    const pantalla = await abrir('hoja', 'bedrock')

    for (const texto of [CON_IA, SIN_IA, COPIADO]) expect(pantalla.text()).not.toContain(texto)
  })
})
