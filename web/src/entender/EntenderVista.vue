<script setup lang="ts">
import ControlAudio from '../compartido/audio/ControlAudio.vue'
import { unirFrases } from '../compartido/audio/unirFrases'
import AvancePasos from '../compartido/AvancePasos.vue'
import TituloPaso from '../compartido/TituloPaso.vue'
import VistaConsulta from '../compartido/VistaConsulta.vue'

defineProps<{ id: string }>()

const TITULO = 'Qué le encontraron'
</script>

<template>
  <VistaConsulta v-slot="{ consulta }" :id="id" :paso="2">
    <TituloPaso :texto="TITULO" />
    <ControlAudio :url="consulta.audios.entender" :texto="unirFrases([TITULO, ...consulta.explicacion])" />
    <div class="rejilla">
      <div v-for="(frase, i) in consulta.explicacion" :key="i" class="tarjeta">
        <p class="frase">{{ frase }}</p>
      </div>
    </div>
    <AvancePasos :siguiente="`/consulta/${id}/actuar`" volver="/" />
  </VistaConsulta>
</template>
