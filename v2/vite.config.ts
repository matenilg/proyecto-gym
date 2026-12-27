// Vite arma la app; los plugins agregan Svelte (pantallas) y el PWA (instalable y sin internet).
import { svelte } from "@sveltejs/vite-plugin-svelte";
import { VitePWA } from "vite-plugin-pwa";
import { defineConfig } from "vitest/config"; // el de Vite, más la sección "test" de Vitest

const FONDO = "#1C1410"; // misma paleta de la v1 (.streamlit/config.toml)

export default defineConfig({
  base: "./", // rutas relativas: funciona en cualquier carpeta de GitHub Pages (ej. /v2/)
  plugins: [
    svelte(),
    VitePWA({
      registerType: "prompt", // con versión nueva, la app pregunta antes de recargar
      includeAssets: ["iconos/*.png"],
      manifest: {
        name: "Fornnido",
        short_name: "Fornnido",
        description: "Registro de entrenamiento con sugerencias explicables.",
        lang: "es",
        start_url: "./",
        scope: "./",
        display: "standalone",
        background_color: FONDO,
        theme_color: FONDO,
        icons: [
          { src: "iconos/icono-192.png", sizes: "192x192", type: "image/png" },
          { src: "iconos/icono-512.png", sizes: "512x512", type: "image/png" },
          { src: "iconos/icono-maskable-512.png", sizes: "512x512", type: "image/png", purpose: "maskable" },
        ],
      },
      workbox: { globPatterns: ["**/*.{js,css,html,png,svg,webmanifest,wasm}"] }, // todo se guarda para usar sin internet
    }),
  ],
  // SQLite (wasm): Vite no debe pre-empaquetarlo, y el worker usa módulos modernos (import/await).
  optimizeDeps: { exclude: ["@sqlite.org/sqlite-wasm"] },
  worker: { format: "es" },
  test: { include: ["src/**/*.test.ts"] }, // Vitest: lógica. Las pruebas en navegador (e2e/) son de Playwright.
});
