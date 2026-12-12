import { describe, expect, it } from 'vitest'
import { montarEn, simularApi } from '../pruebas/montar'

describe('recorrido', () => {
  it('en /consulta/presion-arterial/actuar pide esa consulta y muestra el paso 3', async () => {
    const pedir = simularApi()
    const { pantalla } = await montarEn('/consulta/presion-arterial/actuar')

    expect(pedir).toHaveBeenCalledWith('/api/consultas/presion-arterial', expect.anything())
    expect(pantalla.text()).toContain('Paso 3 de 4: Actuar')
    expect(pantalla.get('[aria-current="step"]').text()).toContain('Actuar (ahora)')
    expect(pantalla.text()).toContain('Es una demostración. Los datos son inventados.')
  })

  it('al cambiar de paso mueve el foco al título y no vuelve a pedir la consulta', async () => {
    const pedir = simularApi()
    const { router, ir } = await montarEn('/consulta/presion-arterial/entender')

    await ir(() => router.push('/consulta/presion-arterial/alarmas'))

    expect(document.activeElement?.tagName).toBe('H1')
    expect(document.activeElement?.textContent).toBe('Cuándo pedir ayuda ya')
    expect(pedir).toHaveBeenCalledTimes(1)
  })

  it('una ruta desconocida lleva al inicio', async () => {
    const { router } = await montarEn('/no-existe')
    expect(router.currentRoute.value.path).toBe('/')
  })
})
