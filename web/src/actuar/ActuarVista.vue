<script setup lang="ts">
import VistaConsulta from '../compartido/VistaConsulta.vue'
import ContenidoActuar from './ContenidoActuar.vue'

defineProps<{ id: string }>()
</script>

<template>
  <VistaConsulta v-slot="{ consulta }" :id="id" :paso="3">
    <ContenidoActuar :consulta="consulta" />
  </VistaConsulta>
</template>
