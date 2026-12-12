<script setup lang="ts">
import IconoSvg from '../compartido/IconoSvg.vue'
import type { Alarma } from '../compartido/tipos'

defineProps<{ alarma: Alarma }>()
</script>

<template>
  <div class="alarma">
    <div class="alarma__encabezado">
      <IconoSvg nombre="alarma" />
      <span>Señal de alarma</span>
    </div>
    <div class="alarma__cuerpo">
      <strong>{{ alarma.titulo }}</strong>
      <p>{{ alarma.detalle }}</p>
    </div>
  </div>
</template>
