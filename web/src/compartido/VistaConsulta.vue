<script setup lang="ts">
import Cargando from './Cargando.vue'
import ErrorConsulta from './ErrorConsulta.vue'
import { marcarCambio } from './foco'
import MarcoPaso from './MarcoPaso.vue'
import { useConsulta } from './useConsulta'

const props = defineProps<{ id: string; paso: 2 | 3 | 4 }>()
const { consulta, fallo, reintentar } = useConsulta(props.id)

function intentarOtraVez() {
  marcarCambio()
  reintentar()
}
</script>

<template>
  <MarcoPaso :paso="paso">
    <slot v-if="consulta" :consulta="consulta" />
    <ErrorConsulta v-else-if="fallo" @reintentar="intentarOtraVez" />
    <Cargando v-else />
  </MarcoPaso>
</template>
