<script lang="ts">
export const TRAZOS = {
  siguiente: 'M5 12h14M13 6l6 6-6 6',
  volver: 'M19 12H5M11 6l-6 6 6 6',
  listo: 'M4 12l5 5L20 6',
  demostracion: 'M12 3a9 9 0 100 18 9 9 0 000-18zM12 11v6M12 7v.5',
  alarma: 'M12 3L2 21h20L12 3zM12 10v5M12 18v.5',
  telefono: 'M5 3h4l2 5-3 2a12 12 0 006 6l2-3 5 2v4a2 2 0 01-2 2A16 16 0 013 5a2 2 0 012-2z',
  medicamento: 'M7 8h10a4 4 0 010 8H7a4 4 0 010-8zM12 8v8',
  calendario: 'M5 5h14a2 2 0 012 2v12a2 2 0 01-2 2H5a2 2 0 01-2-2V7a2 2 0 012-2zM3 10h18M8 3v4M16 3v4',
  imprimir: 'M7 9V3h10v6M7 17H3V9h18v8h-4M7 14h10v7H7z',
  escuchar: 'M7 5l12 7-12 7V5z',
  pausar: 'M8 5v14M16 5v14',
  repetir: 'M4 12a8 8 0 108-8H6M9 1L6 4l3 3',
} as const

export type NombreIcono = keyof typeof TRAZOS
</script>

<script setup lang="ts">
defineProps<{ nombre: NombreIcono }>()
</script>

<template>
  <svg aria-hidden="true" focusable="false" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor"
    stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
    <path :d="TRAZOS[nombre]" />
  </svg>
</template>
