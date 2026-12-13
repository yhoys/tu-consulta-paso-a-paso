import tailwindcss from '@tailwindcss/vite'
import vue from '@vitejs/plugin-vue'
import { fileURLToPath } from 'node:url'
import { searchForWorkspaceRoot } from 'vite'
import { defineConfig } from 'vitest/config'
import { datosDeDemostracion } from './dev-datos/plugin.ts'

export default defineConfig({
  plugins: [vue(), tailwindcss(), datosDeDemostracion()],
  server: {
    fs: {
      // "Ver el documento original" importa estos tres archivos, que están fuera de web/.
      allow: [
        searchForWorkspaceRoot(process.cwd()),
        ...['presion-arterial', 'diabetes-tipo-2', 'infeccion-respiratoria'].map((id) =>
          fileURLToPath(new URL(`../backend/src/datos/${id}.json`, import.meta.url)),
        ),
      ],
    },
  },
  test: {
    environment: 'jsdom',
    setupFiles: ['./pruebas/preparar.ts'],
    restoreMocks: true,
    unstubGlobals: true,
  },
})
