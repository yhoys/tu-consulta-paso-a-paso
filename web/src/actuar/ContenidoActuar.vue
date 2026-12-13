<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import ControlAudio from '../compartido/audio/ControlAudio.vue'
import { unirFrases } from '../compartido/audio/unirFrases'
import AvancePasos from '../compartido/AvancePasos.vue'
import EtiquetaProcedencia from '../compartido/EtiquetaProcedencia.vue'
import IconoSvg from '../compartido/IconoSvg.vue'
import TarjetaLista from '../compartido/TarjetaLista.vue'
import type { Consulta } from '../compartido/tipos'
import TituloPaso from '../compartido/TituloPaso.vue'
import { posicionActual } from './posiciones'
import TarjetaMedicamento from './TarjetaMedicamento.vue'

const props = defineProps<{ consulta: Consulta }>()
const route = useRoute()

/** Una pantalla por medicamento. Cuidados y exámenes van debajo del último, igual que en su audio grabado. */
const listas = computed(() =>
  [
    { titulo: 'Sus cuidados', elementos: props.consulta.cuidados },
    { titulo: 'Sus exámenes', elementos: props.consulta.examenes },
  ].filter((lista) => lista.elementos.length),
)
const total = computed(() => props.consulta.medicamentos.length)
const posicion = computed(() => posicionActual(route.query.m, total.value))
const medicamento = computed(() => props.consulta.medicamentos[posicion.value - 1])
const listasVisibles = computed(() => (posicion.value >= total.value ? listas.value : []))

const textoLeido = computed(() => {
  const m = medicamento.value
  const delMedicamento = m
    ? [m.nombre, m.paraQue, `Cuánto: ${m.cuanto}`, `A qué hora: ${m.hora}`, `Cada cuánto: ${m.frecuencia}`]
    : []
  const deLasListas = listasVisibles.value.flatMap((lista) => [lista.titulo, ...lista.elementos])
  return unirFrases(['Qué debe hacer', ...delMedicamento, ...deLasListas])
})

const base = computed(() => `/consulta/${props.consulta.id}`)
const pantallaNumero = (m: number) => ({ path: `${base.value}/actuar`, query: { m } })
const siguiente = computed(() =>
  posicion.value < total.value ? pantallaNumero(posicion.value + 1) : `${base.value}/alarmas`,
)
const volver = computed(() => (posicion.value > 1 ? pantallaNumero(posicion.value - 1) : `${base.value}/entender`))
</script>

<template>
  <!-- La clave recrea título y audio: el foco salta al título y la lectura anterior se calla. -->
  <TituloPaso :key="`titulo-${posicion}`" texto="Qué debe hacer" />
  <template v-if="medicamento">
    <p><strong>Medicamento {{ posicion }} de {{ consulta.medicamentos.length }}</strong></p>
    <EtiquetaProcedencia>Copiado de su documento</EtiquetaProcedencia>
    <TarjetaMedicamento :medicamento="medicamento" />
  </template>
  <template v-for="lista in listasVisibles" :key="lista.titulo">
    <EtiquetaProcedencia>Copiado de su documento</EtiquetaProcedencia>
    <TarjetaLista v-bind="lista" />
  </template>
  <ControlAudio :key="`audio-${posicion}`" :url="medicamento ? (consulta.audios.actuar[posicion - 1] ?? null) : null"
    :texto="textoLeido" />
  <RouterLink class="boton boton--secundario accion-principal" :to="`${base}/alarmas`">
    <IconoSvg nombre="alarma" />
    <span>Ver señales de alarma</span>
  </RouterLink>
  <AvancePasos :siguiente="siguiente" :volver="volver" />
</template>
