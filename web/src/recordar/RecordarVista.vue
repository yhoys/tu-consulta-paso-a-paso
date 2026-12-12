<script setup lang="ts">
import { RouterLink } from 'vue-router'
import ControlAudio from '../compartido/audio/ControlAudio.vue'
import { unirFrases } from '../compartido/audio/unirFrases'
import AvancePasos from '../compartido/AvancePasos.vue'
import IconoSvg from '../compartido/IconoSvg.vue'
import TarjetaLista from '../compartido/TarjetaLista.vue'
import type { Consulta } from '../compartido/tipos'
import TituloPaso from '../compartido/TituloPaso.vue'
import VistaConsulta from '../compartido/VistaConsulta.vue'
import { formatearFecha } from './fecha'
import TarjetaCita from './TarjetaCita.vue'

defineProps<{ id: string }>()

function textoLeido({ cita, preguntas }: Consulta) {
  const deLaCita = cita ? ['Próxima cita', formatearFecha(cita.fecha), cita.hora, cita.motivo] : []
  const dePreguntas = preguntas.length ? ['Preguntas para el médico', ...preguntas] : []
  return unirFrases(['Para recordar', ...deLaCita, ...dePreguntas])
}
</script>

<template>
  <VistaConsulta v-slot="{ consulta }" :id="id" :paso="4">
    <TituloPaso texto="Para recordar" />
    <div class="rejilla rejilla--2">
      <TarjetaCita v-if="consulta.cita" :cita="consulta.cita" />
      <TarjetaLista v-if="consulta.preguntas.length" titulo="Preguntas para el médico" :elementos="consulta.preguntas" />
    </div>
    <RouterLink class="boton accion-principal" :to="`/consulta/${id}/hoja`">
      <IconoSvg nombre="imprimir" />
      <span>Imprimir mi hoja</span>
    </RouterLink>
    <ControlAudio :url="consulta.audios.recordar" :texto="textoLeido(consulta)" />
    <AvancePasos siguiente="/" texto-siguiente="Terminar" :volver="`/consulta/${id}/alarmas`" />
  </VistaConsulta>
</template>
