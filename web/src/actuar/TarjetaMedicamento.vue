<script setup lang="ts">
import IconoSvg from '../compartido/IconoSvg.vue'
import type { Medicamento } from '../compartido/tipos'

defineProps<{ medicamento: Medicamento }>()
</script>

<template>
  <article class="tarjeta medicamento">
    <div class="tarjeta__titulo">
      <IconoSvg nombre="medicamento" />
      <h2>{{ medicamento.nombre }}</h2>
    </div>
    <p v-if="medicamento.paraQue">{{ medicamento.paraQue }}</p>
    <dl>
      <div><dt>Cuánto</dt><dd>{{ medicamento.cuanto }}</dd></div>
      <div><dt>A qué hora</dt><dd>{{ medicamento.hora }}</dd></div>
      <div><dt>Cada cuánto</dt><dd>{{ medicamento.frecuencia }}</dd></div>
    </dl>
  </article>
</template>
