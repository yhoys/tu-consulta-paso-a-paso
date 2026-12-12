import { START_LOCATION, createRouter, createWebHashHistory, type RouterHistory } from 'vue-router'
import { marcarCambio } from './compartido/foco'
import PasoPendiente from './compartido/PasoPendiente.vue'

const paso = (nombre: string, numero: 2 | 3 | 4, titulo: string) => ({
  path: `/consulta/:id/${nombre}`,
  component: PasoPendiente,
  props: (ruta: { params: Record<string, unknown> }) => ({ id: String(ruta.params.id), paso: numero, titulo }),
})

export function crearRouter(historial: RouterHistory = createWebHashHistory()) {
  const router = createRouter({
    history: historial,
    routes: [
      { path: '/', component: { render: () => null } },
      paso('entender', 2, 'Qué le encontraron'),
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
