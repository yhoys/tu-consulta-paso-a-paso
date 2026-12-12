import { createApp } from 'vue'
import App from './App.vue'
import { aplicarTamanoGuardado } from './compartido/tamanoTexto'
import './compartido/estilos/principal.css'
import { crearRouter } from './router'

aplicarTamanoGuardado()
createApp(App).use(crearRouter()).mount('#app')
