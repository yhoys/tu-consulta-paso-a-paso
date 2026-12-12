<script setup lang="ts">
import { TAMANOS, cambiarTamano, tamano } from './tamanoTexto'
</script>

<template>
  <div class="grupo" role="group" aria-label="Tamaño del texto">
    <button type="button" class="boton boton--secundario" aria-label="Reducir el texto" :class="{ 'es-deshabilitado': tamano === TAMANOS[0] }" :aria-disabled="tamano === TAMANOS[0]"
      @click="cambiarTamano(-1)">
      <span>A−</span>
    </button>
    <span class="texto-valor" aria-live="polite">{{ tamano }} %</span>
    <button type="button" class="boton boton--secundario" aria-label="Agrandar el texto"
      :class="{ 'es-deshabilitado': tamano === TAMANOS[TAMANOS.length - 1] }"
      :aria-disabled="tamano === TAMANOS[TAMANOS.length - 1]" @click="cambiarTamano(1)">
      <span>A+</span>
    </button>
  </div>
</template>
