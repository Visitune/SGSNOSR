import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// App statique : aucune source appelée depuis le navigateur.
// Tout le flux provient de public/data/digest.json (généré par GitHub Actions).
export default defineConfig({
  plugins: [react()],
})
