import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import type { Connect, Plugin } from 'vite'

const IDS = ['presion-arterial', 'diabetes-tipo-2', 'infeccion-respiratoria']

/** Responde GET /api/consultas/{id} con datos inventados. Solo en `vite` (desarrollo): no entra en el build. */
export function datosDeDemostracion(): Plugin {
  const responder: Connect.NextHandleFunction = (pedido, respuesta) => {
    const id = (pedido.url ?? '').split('?')[0].slice(1)
    respuesta.setHeader('Content-Type', 'application/json; charset=utf-8')
    if (!IDS.includes(id)) {
      respuesta.statusCode = 404
      respuesta.end('{"error":"no_encontrada"}')
      return
    }
    respuesta.end(readFileSync(fileURLToPath(new URL(`./${id}.json`, import.meta.url))))
  }

  return {
    name: 'datos-de-demostracion',
    apply: 'serve',
    configureServer: (servidor) => {
      servidor.middlewares.use('/api/consultas', responder)
    },
  }
}
