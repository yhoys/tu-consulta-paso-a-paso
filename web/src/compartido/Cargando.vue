<script setup lang="ts">
import { RouterLink } from 'vue-router'
import IconoSvg from './IconoSvg.vue'
import TituloPaso from './TituloPaso.vue'
</script>

<template>
  <div role="status">
    <TituloPaso texto="Estamos preparando su resumen" />
    <p>Tarda unos segundos. No necesita hacer nada.</p>
  </div>
  <div v-for="n in 3" :key="n" class="tarjeta" aria-hidden="true">
    <div class="esqueleto" style="width: 70%; height: 1.5rem" />
    <div class="esqueleto" />
    <div class="esqueleto" style="width: 55%" />
  </div>
  <div class="avance">
    <RouterLink class="boton boton--secundario boton--bloque" to="/">
      <IconoSvg nombre="volver" />
      <span>Cancelar</span>
    </RouterLink>
  </div>
</template>
