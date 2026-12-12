<script setup lang="ts">
import IconoSvg from '../compartido/IconoSvg.vue'
import type { Cita } from '../compartido/tipos'
import { formatearFecha } from './fecha'

defineProps<{ cita: Cita }>()
</script>

<template>
  <div class="tarjeta">
    <div class="tarjeta__titulo">
      <IconoSvg nombre="calendario" />
      <h2>Próxima cita</h2>
    </div>
    <p class="frase">{{ formatearFecha(cita.fecha) }}</p>
    <p>{{ cita.hora }} · {{ cita.motivo }}</p>
  </div>
</template>
