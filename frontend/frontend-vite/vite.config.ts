import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react-swc'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  base: '/tictactoe/',
  preview: {
    allowedHosts: ['tictactoe-frontend'], // allow proxy container to access
    //allowedHosts: ['yourdomain.com', 'www.yourdomain.com'],
  }
})
