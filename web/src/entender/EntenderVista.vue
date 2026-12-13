<script setup lang="ts">
import ControlAudio from '../compartido/audio/ControlAudio.vue'
import { unirFrases } from '../compartido/audio/unirFrases'
import AvancePasos from '../compartido/AvancePasos.vue'
import EtiquetaProcedencia from '../compartido/EtiquetaProcedencia.vue'
import TituloPaso from '../compartido/TituloPaso.vue'
import VistaConsulta from '../compartido/VistaConsulta.vue'
import DocumentoOriginal from './DocumentoOriginal.vue'

defineProps<{ id: string }>()

const TITULO = 'Qué le encontraron'
// Con un origen que no esté aquí no se afirma nada.
const PROCEDENCIA = new Map([
  ['bedrock', 'Explicado con IA y revisado por una persona'],
  ['manual', 'Escrito y revisado por una persona'],
])
</script>

<template>
  <VistaConsulta v-slot="{ consulta }" :id="id" :paso="2">
    <TituloPaso :texto="TITULO" />
    <ControlAudio :url="consulta.audios.entender" :texto="unirFrases([TITULO, ...consulta.explicacion])" />
    <EtiquetaProcedencia v-if="PROCEDENCIA.has(consulta.origen)">{{ PROCEDENCIA.get(consulta.origen) }}</EtiquetaProcedencia>
    <div class="rejilla">
      <div v-for="(frase, i) in consulta.explicacion" :key="i" class="tarjeta">
        <p class="frase">{{ frase }}</p>
      </div>
    </div>
    <DocumentoOriginal :id="consulta.id" />
    <AvancePasos :siguiente="`/consulta/${id}/actuar`" volver="/" />
  </VistaConsulta>
</template>
