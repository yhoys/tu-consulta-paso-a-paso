<script setup lang="ts">
import { onMounted, useTemplateRef, watchEffect } from 'vue'
import { debeEnfocar } from './foco'

const props = defineProps<{ texto: string }>()
const titulo = useTemplateRef('titulo')

watchEffect(() => {
  document.title = `${props.texto} · Tu consulta, paso a paso`
})

onMounted(() => {
  if (debeEnfocar()) titulo.value?.focus()
})
</script>

<template>
  <h1 ref="titulo" tabindex="-1">{{ texto }}</h1>
</template>
