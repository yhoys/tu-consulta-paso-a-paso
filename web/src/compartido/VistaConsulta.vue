<script setup lang="ts">
import Cargando from './Cargando.vue'
import ErrorConsulta from './ErrorConsulta.vue'
import { marcarCambio } from './foco'
import MarcoPaso from './MarcoPaso.vue'
import type { Consulta } from './tipos'
import { useConsulta } from './useConsulta'

const props = defineProps<{ id: string; paso: 2 | 3 | 4; sinMarco?: boolean }>()
defineSlots<{ default(props: { consulta: Consulta }): unknown }>()
const { consulta, fallo, sinPublicar, reintentar } = useConsulta(props.id)

function intentarOtraVez() {
  marcarCambio()
  reintentar()
}
</script>

<template>
  <slot v-if="consulta && sinMarco" :consulta="consulta" />
  <MarcoPaso v-else :paso="paso">
    <slot v-if="consulta" :consulta="consulta" />
    <ErrorConsulta v-else-if="fallo" :sin-publicar="sinPublicar" @reintentar="intentarOtraVez" />
    <Cargando v-else />
  </MarcoPaso>
</template>
