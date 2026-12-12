<script setup lang="ts">
import { RouterView } from 'vue-router'
</script>

<template>
  <RouterView v-slot="{ Component, route }">
    <!-- La clave recrea la pantalla al cambiar de consulta o de paso. -->
    <component :is="Component" :key="route.path" />
  </RouterView>
</template>
