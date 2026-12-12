<script setup lang="ts">
import { RouterLink } from 'vue-router'
import IconoSvg from '../compartido/IconoSvg.vue'
import VistaConsulta from '../compartido/VistaConsulta.vue'
import HojaImpresa from './HojaImpresa.vue'

defineProps<{ id: string }>()

const imprimir = () => window.print()
</script>

<template>
  <VistaConsulta v-slot="{ consulta }" :id="id" :paso="4" sin-marco>
    <div class="fondo-hoja">
      <div class="herramientas">
        <button type="button" class="boton" @click="imprimir">
          <IconoSvg nombre="imprimir" />
          <span>Imprimir</span>
        </button>
        <RouterLink class="boton boton--secundario" :to="`/consulta/${id}/recordar`">
          <IconoSvg nombre="volver" />
          <span>Volver</span>
        </RouterLink>
      </div>
      <HojaImpresa :consulta="consulta" />
    </div>
  </VistaConsulta>
</template>

<style scoped>
.fondo-hoja {
  min-height: 100vh;
  background: var(--color-inactivo-fondo);
}
.herramientas {
  display: flex;
  flex-wrap: wrap;
  gap: var(--spacing-3);
  justify-content: center;
  padding: var(--spacing-4);
}
@media print {
  .fondo-hoja {
    min-height: 0;
    background: var(--color-fondo);
  }
  .herramientas {
    display: none;
  }
}
</style>
