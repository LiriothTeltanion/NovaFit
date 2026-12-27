import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// Relative base: the same build works from GitHub Pages (/NovaFit/app/) or any static folder.
export default defineConfig({
  base: './',
  plugins: [react(), {
    name: 'journal-policy',
    apply: 'build',
    transformIndexHtml() {
      return [{
        tag: 'meta', injectTo: 'head-prepend',
        attrs: {
          'http-equiv': 'Content-Security-Policy',
          content: "default-src 'self'; connect-src https://api.open-meteo.com; img-src 'self' data:; script-src 'self'; style-src 'self' 'unsafe-inline'; worker-src 'self'; base-uri 'none'; form-action 'none'; object-src 'none'",
        },
      }];
    },
  }],
  test: {
    environment: 'jsdom',
    globals: true,
    setupFiles: ['./src/test-setup.ts'],
  },
});
