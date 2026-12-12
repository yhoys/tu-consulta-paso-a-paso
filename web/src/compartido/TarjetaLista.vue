<script setup lang="ts">
defineProps<{ titulo: string; elementos: string[] }>()
</script>

<template>
  <div class="tarjeta">
    <h2>{{ titulo }}</h2>
    <ul>
      <li v-for="(elemento, i) in elementos" :key="i">{{ elemento }}</li>
    </ul>
  </div>
</template>
