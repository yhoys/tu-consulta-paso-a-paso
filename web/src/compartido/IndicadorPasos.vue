<script setup lang="ts">
import IconoSvg from './IconoSvg.vue'

const PASOS = ['Elegir', 'Entender', 'Actuar', 'Recordar']

defineProps<{ actual: 1 | 2 | 3 | 4 }>()
</script>

<template>
  <nav aria-label="Pasos">
    <p class="pasos__texto">Paso {{ actual }} de 4: <strong>{{ PASOS[actual - 1] }}</strong></p>
    <div class="pasos__barras" aria-hidden="true">
      <span v-for="(nombre, i) in PASOS" :key="nombre" :class="{ lleno: i < actual }" />
    </div>
    <ol class="pasos__lista">
      <li v-for="(nombre, i) in PASOS" :key="nombre" class="paso"
        :class="{ 'paso--listo': i + 1 < actual, 'paso--actual': i + 1 === actual }"
        :aria-current="i + 1 === actual ? 'step' : undefined">
        <IconoSvg v-if="i + 1 < actual" nombre="listo" />
        <span v-else>{{ i + 1 }}</span>
        <span>{{ nombre }}{{ i + 1 < actual ? ' (listo)' : i + 1 === actual ? ' (ahora)' : '' }}</span>
      </li>
    </ol>
  </nav>
</template>
