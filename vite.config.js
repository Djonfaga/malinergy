import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

const hosting = JSON.parse(readFileSync(new URL('./vercel.json', import.meta.url), 'utf8'))
const everyPage = hosting.headers.find(({ source }) => source === '/(.*)').headers

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      // Les pages lisent les mêmes fichiers que les calculs en Python : une seule version des chiffres.
      '@data': fileURLToPath(new URL('./malinergy/data', import.meta.url)),
    },
  },
  build: {
    manifest: true,
    // Les téléphones d'avant 2021 lisent aussi le site.
    target: ['chrome87', 'edge88', 'firefox78', 'safari14'],
  },
  // « npm run preview » envoie les mêmes en-têtes que Vercel : ce qu'ils bloquent se voit ici.
  preview: { headers: Object.fromEntries(everyPage.map(({ key, value }) => [key, value])) },
})
