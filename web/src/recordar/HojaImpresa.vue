<script setup lang="ts">
import IconoSvg from '../compartido/IconoSvg.vue'
import type { Consulta } from '../compartido/tipos'
import TituloPaso from '../compartido/TituloPaso.vue'
import { formatearFecha } from './fecha'
import SeccionHoja from './SeccionHoja.vue'

defineProps<{ consulta: Consulta }>()
</script>

<template>
  <main class="hoja">
    <div class="encabezado">
      <TituloPaso :texto="`Mi consulta: ${consulta.titulo}`" />
      <div>{{ consulta.paciente.nombre }}, {{ consulta.paciente.edad }} años (persona inventada)</div>
      <div class="demostracion">ES UNA DEMOSTRACIÓN. Los datos son inventados. No es una indicación médica.</div>
    </div>
    <SeccionHoja titulo="Qué me encontraron" :elementos="consulta.explicacion" />
    <SeccionHoja v-if="consulta.medicamentos.length" titulo="Mis medicamentos">
      <table role="table">
        <thead role="rowgroup">
          <tr role="row">
            <th scope="col" role="columnheader">Medicamento</th>
            <th scope="col" role="columnheader">Cuánto</th>
            <th scope="col" role="columnheader">A qué hora</th>
            <th scope="col" role="columnheader">Ya lo tomé</th>
          </tr>
        </thead>
        <tbody role="rowgroup">
          <tr role="row" v-for="medicamento in consulta.medicamentos" :key="medicamento.nombre">
            <th scope="row" role="rowheader">{{ medicamento.nombre }}</th>
            <td role="cell" data-etiqueta="Cuánto">{{ medicamento.cuanto }}</td>
            <td role="cell" data-etiqueta="A qué hora">{{ medicamento.hora }}<br />{{ medicamento.frecuencia }}</td>
            <td role="cell" data-etiqueta="Ya lo tomé">☐</td>
          </tr>
        </tbody>
      </table>
    </SeccionHoja>
    <SeccionHoja v-if="consulta.cuidados.length" titulo="Mis cuidados" :elementos="consulta.cuidados" />
    <SeccionHoja v-if="consulta.examenes.length" titulo="Mis exámenes" :elementos="consulta.examenes" />
    <section class="alarmas">
      <h2><IconoSvg nombre="alarma" /><span>SEÑALES DE ALARMA: llame al 123</span></h2>
      <ul>
        <li v-for="alarma in consulta.alarmas" :key="alarma.titulo">{{ alarma.titulo }}: {{ alarma.detalle }}</li>
      </ul>
    </section>
    <SeccionHoja v-if="consulta.cita" titulo="Próxima cita">
      <div><strong>{{ formatearFecha(consulta.cita.fecha) }}, {{ consulta.cita.hora }}.</strong></div>
    </SeccionHoja>
    <SeccionHoja v-if="consulta.preguntas.length" titulo="Preguntas para el médico" :elementos="consulta.preguntas" />
  </main>
</template>

<!-- Medidas de `hoja-impresa.html`. En pantalla se usa rem (crece con el texto); al imprimir, sus píxeles. -->
<style scoped>
.hoja {
  max-width: 210mm;
  margin: 0 auto;
  padding: var(--spacing-4);
  background: var(--color-superficie);
  box-shadow: var(--shadow-2);
  display: flex;
  flex-direction: column;
  gap: 12px;
  line-height: 1.4;
  color: #000;
}
.encabezado {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.demostracion {
  border: 2px dashed #000;
  padding: 5px 10px;
  font-weight: 700;
}
table {
  width: 100%;
  border-collapse: collapse;
}
th,
td {
  padding: 6px 8px;
  border-bottom: 1px solid #000;
  text-align: left;
  vertical-align: top;
}
ul {
  margin: 0;
  padding-left: 20px;
}
.alarmas {
  border: 4px solid #000;
  padding: 10px 14px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.alarmas h2 {
  display: flex;
  gap: 8px;
  align-items: center;
  font-size: var(--text-lg);
}
/* En celular la tabla se apila: con el texto al 200 % cuatro columnas no caben. */
@media screen and (max-width: 600px) {
  table,
  tbody,
  tr,
  th,
  td {
    display: block;
  }
  thead {
    position: absolute;
    width: 1px;
    height: 1px;
    overflow: hidden;
    clip-path: inset(50%);
  }
  th,
  td {
    padding: 4px 0;
    border-bottom: 0;
  }
  td::before {
    content: attr(data-etiqueta) ': ';
    font-weight: 700;
  }
  tr {
    border-bottom: 1px solid #000;
  }
}
@media print {
  .hoja {
    max-width: none;
    margin: 0;
    padding: 0;
    box-shadow: none;
    gap: 10px;
    font-size: 16px;
  }
  .hoja :deep(h1) {
    font-size: 30px;
  }
  .hoja :deep(h2) {
    font-size: 20px;
  }
  section,
  tr {
    break-inside: avoid;
  }
}
@page {
  margin: 11mm;
}
</style>
