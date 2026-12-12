<script setup lang="ts">
defineProps<{ titulo: string; elementos: string[] }>()
</script>

<template>
  <div class="tarjeta">
    <h2>{{ titulo }}</h2>
    <ul>
      <li v-for="elemento in elementos" :key="elemento">{{ elemento }}</li>
    </ul>
  </div>
</template>
