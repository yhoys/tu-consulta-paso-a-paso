<script setup lang="ts">
import MarcoPaso from '../compartido/MarcoPaso.vue'
import TituloPaso from '../compartido/TituloPaso.vue'
import { EJEMPLOS } from './ejemplos'
import TarjetaConsulta from './TarjetaConsulta.vue'
</script>

<template>
  <MarcoPaso :paso="1">
    <TituloPaso texto="¿Qué consulta quiere entender?" />
    <p>Elija un ejemplo. Puede cambiar el tamaño del texto arriba.</p>
    <div class="rejilla rejilla--3">
      <TarjetaConsulta v-for="ejemplo in EJEMPLOS" :key="ejemplo.id" v-bind="ejemplo" />
    </div>
  </MarcoPaso>
</template>
