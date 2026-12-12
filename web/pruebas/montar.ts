import { flushPromises, mount } from '@vue/test-utils'
import { createMemoryHistory } from 'vue-router'
import { vi } from 'vitest'
import App from '../src/App.vue'
import { crearRouter } from '../src/router'
import { olvidarConsultas } from '../src/compartido/useConsulta'
import diabetes from '../dev-datos/diabetes-tipo-2.json'
import infeccion from '../dev-datos/infeccion-respiratoria.json'
import presion from '../dev-datos/presion-arterial.json'
import type { Consulta } from '../src/compartido/tipos'

export const consultas = {
  presion: presion as Consulta,
  diabetes: diabetes as Consulta,
  infeccion: infeccion as Consulta,
}

export function respuesta(cuerpo: unknown, status = 200) {
  return new Response(JSON.stringify(cuerpo), { status })
}

export function simularApi(consulta: Consulta = consultas.presion) {
  const pedir = vi.fn(async () => respuesta(consulta))
  vi.stubGlobal('fetch', pedir)
  return pedir
}

export async function montarEn(ruta: string) {
  olvidarConsultas()
  const router = crearRouter(createMemoryHistory())
  router.push(ruta)
  await router.isReady()
  const pantalla = mount(App, { global: { plugins: [router] }, attachTo: document.body })
  await flushPromises()
  const ir = async (accion: () => Promise<unknown>) => {
    await accion()
    await flushPromises()
  }
  return { pantalla, router, ir }
}
