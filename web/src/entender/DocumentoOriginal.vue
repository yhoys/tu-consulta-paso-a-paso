<script setup lang="ts">
import { computed } from 'vue'
import SeccionDocumento from './SeccionDocumento.vue'
import { documentoOriginal } from './documentoOriginal'

const props = defineProps<{ id: string }>()
const documento = computed(() => documentoOriginal(props.id))
</script>

<template>
  <!-- `print:hidden` va en un envoltorio: las clases del design system ganan a las utilidades. -->
  <div v-if="documento" class="print:hidden">
    <details class="group">
      <summary class="boton boton--secundario boton--bloque">
        <span class="group-open:hidden">Ver el documento original</span>
        <span class="hidden group-open:inline">Ocultar el documento original</span>
      </summary>
      <div class="tarjeta mt-4">
        <h2>Documento original: es un ejemplo inventado</h2>
        <SeccionDocumento titulo="Paciente" :elementos="documento.pacientes" />
        <SeccionDocumento titulo="Diagnóstico" :elementos="documento.diagnosticos" />
        <SeccionDocumento titulo="Observaciones" :elementos="documento.observaciones" />
        <h3>Medicamentos</h3>
        <div v-for="(medicamento, i) in documento.medicamentos" :key="i" class="medicamento">
          <p><strong>{{ medicamento.nombre }}</strong></p>
          <dl>
            <div><dt>Indicación</dt><dd>{{ medicamento.indicacion }}</dd></div>
            <div><dt>Dosis</dt><dd>{{ medicamento.dosis }}</dd></div>
            <div><dt>Horario</dt><dd>{{ medicamento.horario }}</dd></div>
            <div><dt>Frecuencia</dt><dd>{{ medicamento.frecuencia }}</dd></div>
          </dl>
        </div>
        <SeccionDocumento titulo="Plan" :elementos="documento.planes" />
        <SeccionDocumento titulo="Cuidados" :elementos="documento.cuidados" />
        <SeccionDocumento titulo="Exámenes" :elementos="documento.examenes" />
        <SeccionDocumento titulo="Señales de alarma" :elementos="documento.alarmas" />
        <SeccionDocumento titulo="Preguntas" :elementos="documento.preguntas" />
        <SeccionDocumento titulo="Cita" :elementos="documento.citas" />
      </div>
    </details>
  </div>
</template>
