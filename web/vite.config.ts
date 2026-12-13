import tailwindcss from '@tailwindcss/vite'
import vue from '@vitejs/plugin-vue'
import { defineConfig } from 'vitest/config'
import { datosDeDemostracion } from './dev-datos/plugin.ts'

export default defineConfig({
  plugins: [vue(), tailwindcss(), datosDeDemostracion()],
  test: {
    environment: 'jsdom',
    setupFiles: ['./pruebas/preparar.ts'],
    restoreMocks: true,
    unstubGlobals: true,
  },
})
