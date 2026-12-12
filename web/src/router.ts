import { START_LOCATION, createRouter, createWebHashHistory, type RouterHistory } from 'vue-router'
import { marcarCambio } from './compartido/foco'
import PasoPendiente from './compartido/PasoPendiente.vue'
import ElegirVista from './elegir/ElegirVista.vue'
import EntenderVista from './entender/EntenderVista.vue'

const paso = (nombre: string, numero: 2 | 3 | 4, titulo: string) => ({
  path: `/consulta/:id/${nombre}`,
  component: PasoPendiente,
  props: (ruta: { params: Record<string, unknown> }) => ({ id: String(ruta.params.id), paso: numero, titulo }),
})

export function crearRouter(historial: RouterHistory = createWebHashHistory()) {
  const router = createRouter({
    history: historial,
    routes: [
      { path: '/', component: ElegirVista },
      { path: '/consulta/:id/entender', component: EntenderVista, props: true },
      paso('actuar', 3, 'Qué debe hacer'),
      paso('alarmas', 3, 'Cuándo pedir ayuda ya'),
      paso('recordar', 4, 'Para recordar'),
      { path: '/:resto(.*)*', redirect: '/' },
    ],
    scrollBehavior: () => ({ top: 0 }),
  })
  router.beforeEach((_destino, origen) => {
    if (origen !== START_LOCATION) marcarCambio()
  })
  return router
}
