<script setup lang="ts">
defineProps<{ titulo: string; elementos?: string[] }>()
</script>

<template>
  <section>
    <h2>{{ titulo }}</h2>
    <slot>
      <ul>
        <li v-for="elemento in elementos" :key="elemento">{{ elemento }}</li>
      </ul>
    </slot>
  </section>
</template>

<style scoped>
section {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
h2 {
  font-size: var(--text-lg);
  border-bottom: 2px solid #000;
  padding-bottom: 3px;
}
ul {
  margin: 0;
  padding-left: 20px;
}
@media print {
  h2 {
    font-size: 20px;
  }
}
</style>
