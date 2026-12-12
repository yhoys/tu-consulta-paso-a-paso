import { START_LOCATION, createRouter, createWebHashHistory, type RouterHistory } from 'vue-router'
import AlarmasVista from './actuar/AlarmasVista.vue'
import ActuarVista from './actuar/ActuarVista.vue'
import { marcarCambio } from './compartido/foco'
import ElegirVista from './elegir/ElegirVista.vue'
import EntenderVista from './entender/EntenderVista.vue'
import HojaVista from './recordar/HojaVista.vue'
import RecordarVista from './recordar/RecordarVista.vue'

const PASOS = {
  entender: EntenderVista,
  actuar: ActuarVista,
  alarmas: AlarmasVista,
  recordar: RecordarVista,
  hoja: HojaVista,
}

export function crearRouter(historial: RouterHistory = createWebHashHistory()) {
  const router = createRouter({
    history: historial,
    routes: [
      { path: '/', component: ElegirVista },
      ...Object.entries(PASOS).map(([paso, component]) => ({
        path: `/consulta/:id/${paso}`,
        component,
        props: true,
      })),
      { path: '/:resto(.*)*', redirect: '/' },
    ],
    scrollBehavior: () => ({ top: 0 }),
  })
  router.beforeEach((_destino, origen) => {
    if (origen !== START_LOCATION) marcarCambio()
  })
  return router
}
