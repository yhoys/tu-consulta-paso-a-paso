<script setup lang="ts">
import { RouterLink, type RouteLocationRaw } from 'vue-router'
import IconoSvg from './IconoSvg.vue'

withDefaults(defineProps<{ siguiente: RouteLocationRaw; volver: RouteLocationRaw; textoSiguiente?: string }>(), {
  textoSiguiente: 'Siguiente',
})
</script>

<template>
  <div class="avance">
    <RouterLink class="boton boton--bloque" :to="siguiente">
      <span>{{ textoSiguiente }}</span>
      <IconoSvg nombre="siguiente" />
    </RouterLink>
    <RouterLink class="boton boton--secundario boton--bloque" :to="volver">
      <IconoSvg nombre="volver" />
      <span>Volver</span>
    </RouterLink>
  </div>
</template>
