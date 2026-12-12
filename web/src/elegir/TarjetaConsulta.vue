<script setup lang="ts">
import { RouterLink } from 'vue-router'
import IconoSvg from '../compartido/IconoSvg.vue'

defineProps<{ id: string; titulo: string; resumen: string }>()
</script>

<template>
  <RouterLink class="tarjeta" :to="`/consulta/${id}/entender`">
    <h2>{{ titulo }}</h2>
    <p>{{ resumen }}</p>
    <span class="tarjeta__accion">Ver esta consulta<IconoSvg nombre="siguiente" /></span>
  </RouterLink>
</template>
