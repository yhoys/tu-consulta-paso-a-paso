<script setup lang="ts">
import ControlAudio from '../compartido/audio/ControlAudio.vue'
import { unirFrases } from '../compartido/audio/unirFrases'
import AvancePasos from '../compartido/AvancePasos.vue'
import IconoSvg from '../compartido/IconoSvg.vue'
import type { Consulta } from '../compartido/tipos'
import TituloPaso from '../compartido/TituloPaso.vue'
import VistaConsulta from '../compartido/VistaConsulta.vue'
import AvisoAlarma from './AvisoAlarma.vue'

defineProps<{ id: string }>()

const TITULO = 'Cuándo pedir ayuda ya'
const INDICACION = 'Si le pasa cualquiera de estas cosas, llame al 123.'

const textoLeido = (consulta: Consulta) =>
  unirFrases([TITULO, INDICACION, ...consulta.alarmas.flatMap((a) => [a.titulo, a.detalle])])
</script>

<template>
  <VistaConsulta v-slot="{ consulta }" :id="id" :paso="3">
    <TituloPaso :texto="TITULO" />
    <p class="frase">{{ INDICACION }}</p>
    <a class="boton boton--alarma accion-principal" href="tel:123">
      <IconoSvg nombre="telefono" />
      <span>Llamar al 123</span>
    </a>
    <div class="rejilla rejilla--2">
      <AvisoAlarma v-for="alarma in consulta.alarmas" :key="alarma.titulo" :alarma="alarma" />
    </div>
    <ControlAudio :url="consulta.audios.alarmas" :texto="textoLeido(consulta)" />
    <AvancePasos :siguiente="`/consulta/${id}/recordar`" :volver="`/consulta/${id}/actuar?m=ultimo`" />
  </VistaConsulta>
</template>
