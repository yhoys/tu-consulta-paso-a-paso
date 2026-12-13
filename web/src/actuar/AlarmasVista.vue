<script setup lang="ts">
import ControlAudio from '../compartido/audio/ControlAudio.vue'
import { unirFrases } from '../compartido/audio/unirFrases'
import AvancePasos from '../compartido/AvancePasos.vue'
import EtiquetaProcedencia from '../compartido/EtiquetaProcedencia.vue'
import IconoSvg from '../compartido/IconoSvg.vue'
import type { Alarma, Consulta } from '../compartido/tipos'
import TituloPaso from '../compartido/TituloPaso.vue'
import VistaConsulta from '../compartido/VistaConsulta.vue'
import AvisoAlarma from './AvisoAlarma.vue'

defineProps<{ id: string }>()

const TITULO = 'Cuándo pedir ayuda ya'
const INDICACION = 'Si le pasa cualquiera de estas cosas, llame al 123.'

// Lo leído en voz alta es igual al guion del audio grabado (backend/src/audios.py).
const INDICACION_LEIDA = 'Llame al uno, dos, tres si le pasa cualquiera de estas cosas.'
const ORDINALES = ['Primera', 'Segunda', 'Tercera', 'Cuarta', 'Quinta', 'Sexta', 'Séptima', 'Octava', 'Novena', 'Décima']

const enFrase = (texto: string) => {
  const limpio = texto.replace(/[ .]+$/, '')
  return limpio.charAt(0).toLowerCase() + limpio.slice(1)
}

const senal = ({ titulo, detalle }: Alarma, i: number) => {
  const anuncio = i < ORDINALES.length ? `${ORDINALES[i]} señal` : `Señal ${i + 1}`
  return `${anuncio}: ${enFrase(titulo)}, ${enFrase(detalle)}.`
}

const textoLeido = (consulta: Consulta) => unirFrases([TITULO, INDICACION_LEIDA, ...consulta.alarmas.map(senal)])
</script>

<template>
  <VistaConsulta v-slot="{ consulta }" :id="id" :paso="3">
    <TituloPaso :texto="TITULO" />
    <p class="frase">{{ INDICACION }}</p>
    <a class="boton boton--alarma accion-principal" href="tel:123">
      <IconoSvg nombre="telefono" />
      <span>Llamar al 123</span>
    </a>
    <EtiquetaProcedencia>Copiado de su documento</EtiquetaProcedencia>
    <div class="rejilla rejilla--2">
      <AvisoAlarma v-for="(alarma, i) in consulta.alarmas" :key="i" :alarma="alarma" />
    </div>
    <ControlAudio :url="consulta.audios.alarmas" :texto="textoLeido(consulta)" />
    <AvancePasos :siguiente="`/consulta/${id}/recordar`" :volver="`/consulta/${id}/actuar?m=ultimo`" />
  </VistaConsulta>
</template>
