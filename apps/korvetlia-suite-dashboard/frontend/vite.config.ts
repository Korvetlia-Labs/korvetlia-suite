import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// Build 100% local: sem CDN, sem telemetria, sem proxies remotos.
export default defineConfig({
  plugins: [react()],
  base: '/',
  build: {
    outDir: 'dist',
    emptyOutDir: true,
    sourcemap: false,
    target: 'es2020',
    chunkSizeWarningLimit: 1600,
  },
  server: {
    port: 5173,
    strictPort: true,
    proxy: {
      '/api': 'http://127.0.0.1:7878',
    },
  },
});
