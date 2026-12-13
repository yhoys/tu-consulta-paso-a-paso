<script setup lang="ts">
defineProps<{ titulo: string; elementos: string[] }>()
</script>

<template>
  <template v-if="elementos.length">
    <h3>{{ titulo }}</h3>
    <ul>
      <li v-for="(elemento, i) in elementos" :key="i">{{ elemento }}</li>
    </ul>
  </template>
</template>
