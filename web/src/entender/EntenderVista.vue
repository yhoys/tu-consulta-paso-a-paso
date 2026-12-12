<script setup lang="ts">
import AvancePasos from '../compartido/AvancePasos.vue'
import TituloPaso from '../compartido/TituloPaso.vue'
import VistaConsulta from '../compartido/VistaConsulta.vue'

defineProps<{ id: string }>()
</script>

<template>
  <VistaConsulta v-slot="{ consulta }" :id="id" :paso="2">
    <TituloPaso texto="Qué le encontraron" />
    <div class="rejilla">
      <div v-for="frase in consulta.explicacion" :key="frase" class="tarjeta">
        <p class="frase">{{ frase }}</p>
      </div>
    </div>
    <AvancePasos :siguiente="`/consulta/${id}/actuar`" volver="/" />
  </VistaConsulta>
</template>
