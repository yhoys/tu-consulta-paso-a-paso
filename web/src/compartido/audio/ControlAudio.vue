<script setup lang="ts">
import IconoSvg from '../IconoSvg.vue'
import { useAudio } from './useAudio'

defineOptions({ name: 'ControlAudio' })

// Para leer otro contenido hay que recrear el componente (con `key`).
const props = defineProps<{ url: string | null; texto: string }>()
const { alternar, repetir, estado } = useAudio(props.url, props.texto)
</script>

<template>
  <div class="grupo audio" role="group" aria-label="Lectura en voz alta">
    <button type="button" class="boton" @click="alternar">
      <IconoSvg :nombre="estado === 'sonando' ? 'pausar' : 'escuchar'" />
      <span>{{ estado === 'sonando' ? 'Pausar' : 'Escuchar' }}</span>
    </button>
    <button type="button" class="boton boton--secundario" @click="repetir">
      <IconoSvg nombre="repetir" />
      <span>Repetir</span>
    </button>
  </div>
  <p v-if="estado === 'sin-voz'" role="alert">Este navegador no puede leer en voz alta.</p>
</template>
