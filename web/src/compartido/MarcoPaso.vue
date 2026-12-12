<script setup lang="ts">
import AvisoDemostracion from './AvisoDemostracion.vue'
import ControlTexto from './ControlTexto.vue'
import IndicadorPasos from './IndicadorPasos.vue'

defineProps<{ paso: 1 | 2 | 3 | 4 }>()
</script>

<template>
  <AvisoDemostracion />
  <header class="barra">
    <div>
      <span class="marca">Tu consulta, paso a paso</span>
      <ControlTexto />
    </div>
  </header>
  <main class="pantalla">
    <IndicadorPasos :actual="paso" />
    <slot />
  </main>
</template>
