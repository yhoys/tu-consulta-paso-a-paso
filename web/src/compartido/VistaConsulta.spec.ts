import { describe, expect, it, vi } from 'vitest'
import { consultas, montarEn, respuesta } from '../../pruebas/montar'

const RUTA = '/consulta/presion-arterial/entender'
const SIN_PUBLICAR = 'Esta consulta todavía no está disponible. Intente más tarde.'
const SIN_CONEXION = 'Revise su conexión a internet e intente otra vez.'

/** Un 404 en el primer pedido y, al reintentar, lo que se indique. */
async function reintentarTras404(segunda: Response) {
  const pedir = vi.fn().mockResolvedValueOnce(respuesta({ error: 'no encontrada' }, 404)).mockResolvedValueOnce(segunda)
  vi.stubGlobal('fetch', pedir)
  const montada = await montarEn(RUTA)
  expect(montada.pantalla.get('[role="alert"]').text()).toContain(SIN_PUBLICAR)

  await montada.ir(() => montada.pantalla.get('button.accion-principal').trigger('click'))

  expect(pedir).toHaveBeenCalledTimes(2)
  return montada.pantalla
}

describe('VistaConsulta ante una consulta sin publicar', () => {
  it('"Intentar otra vez" vuelve a pedirla y la muestra cuando ya está', async () => {
    const pantalla = await reintentarTras404(respuesta(consultas.presion))

    expect(pantalla.get('h1').text()).toBe('Qué le encontraron')
    expect(document.activeElement).toBe(pantalla.get('h1').element)
  })

  it('si sigue sin publicar, repite el mismo aviso y enfoca el título', async () => {
    const pantalla = await reintentarTras404(respuesta({ error: 'no encontrada' }, 404))

    expect(pantalla.get('[role="alert"]').text()).toContain(SIN_PUBLICAR)
    expect(document.activeElement).toBe(pantalla.get('h1').element)
  })

  it('si el reintento falla por otra causa, vuelve el aviso de conexión', async () => {
    const pantalla = await reintentarTras404(respuesta({ error: 'interno' }, 500))

    expect(pantalla.get('h1').text()).toBe('Algo salió mal')
    expect(pantalla.get('[role="alert"]').text()).toContain(SIN_CONEXION)
    expect(pantalla.get('[role="alert"]').text()).not.toContain(SIN_PUBLICAR)
  })
})
