<script setup lang="ts">
import { RouterLink } from 'vue-router'
import IconoSvg from './IconoSvg.vue'
import TituloPaso from './TituloPaso.vue'

defineProps<{ sinPublicar?: boolean }>()
defineEmits<{ reintentar: [] }>()
</script>

<template>
  <TituloPaso :texto="sinPublicar ? 'Todavía no está disponible' : 'Algo salió mal'" />
  <div role="alert" class="alarma">
    <div class="alarma__encabezado">
      <IconoSvg nombre="alarma" />
      <span>No se pudo abrir</span>
    </div>
    <div class="alarma__cuerpo">
      <p v-if="sinPublicar">Esta consulta todavía no está disponible. Intente más tarde.</p>
      <template v-else>
        <p>No pudimos mostrar esta consulta. Sus datos no se han perdido.</p>
        <p>Revise su conexión a internet e intente otra vez.</p>
      </template>
    </div>
  </div>
  <button type="button" class="boton accion-principal" @click="$emit('reintentar')">
    <IconoSvg nombre="repetir" />
    <span>Intentar otra vez</span>
  </button>
  <div class="avance">
    <RouterLink class="boton boton--secundario boton--bloque" to="/">
      <IconoSvg nombre="volver" />
      <span>Volver al inicio</span>
    </RouterLink>
  </div>
</template>
