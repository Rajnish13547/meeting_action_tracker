/// <reference types="vitest/config" />
import react from '@vitejs/plugin-react'
import { defineConfig, loadEnv } from 'vite'

export default defineConfig(({ mode }) => {
  // The empty prefix loads MAT_PROXY_TARGET from .env as well as the process environment.
  const env = loadEnv(mode, process.cwd(), '')
  const proxy = { '/api': { target: env.MAT_PROXY_TARGET || 'http://127.0.0.1:8000' } }

  return {
    plugins: [react()],
    server: { proxy },
    preview: { proxy },
    test: {
      environment: 'jsdom',
      setupFiles: ['./src/test/setup.ts'],
      restoreMocks: true,
      // Generous, so that a busy machine does not fail tests that take well under a second.
      testTimeout: 20_000,
    },
  }
})
