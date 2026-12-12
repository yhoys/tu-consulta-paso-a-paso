<script setup lang="ts">
import MarcoPaso from './MarcoPaso.vue'
import TituloPaso from './TituloPaso.vue'
import { useConsulta } from './useConsulta'

const props = defineProps<{ id: string; paso: 2 | 3 | 4 }>()
const { consulta, fallo } = useConsulta(props.id)
</script>

<template>
  <MarcoPaso :paso="paso">
    <slot v-if="consulta" :consulta="consulta" />
    <TituloPaso v-else-if="fallo" texto="Algo salió mal" />
    <TituloPaso v-else texto="Estamos preparando su resumen" />
  </MarcoPaso>
</template>
