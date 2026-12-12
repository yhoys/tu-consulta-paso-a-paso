<script setup lang="ts">
import TituloPaso from './TituloPaso.vue'
import VistaConsulta from './VistaConsulta.vue'

defineProps<{ id: string; paso: 2 | 3 | 4; titulo: string }>()
</script>

<template>
  <VistaConsulta :id="id" :paso="paso">
    <TituloPaso :texto="titulo" />
  </VistaConsulta>
</template>
