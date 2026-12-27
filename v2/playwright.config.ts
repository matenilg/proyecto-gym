// Playwright: pruebas en un navegador de verdad, simulando un teléfono (pantalla y toque).
// En el PC usa el Edge instalado (sin descargar otro navegador); en GitHub Actions, Chromium.
import { defineConfig, devices } from "@playwright/test";

const enGitHub = Boolean(process.env.CI);

export default defineConfig({
  testDir: "e2e",
  forbidOnly: enGitHub,
  retries: enGitHub ? 1 : 0,
  use: {
    ...devices["Pixel 7"],
    channel: enGitHub ? undefined : "msedge",
    baseURL: "http://localhost:4173",
  },
  webServer: {
    command: "npm run build && npx vite preview --port 4173 --strictPort",
    url: "http://localhost:4173",
    reuseExistingServer: !enGitHub,
    timeout: 120_000,
  },
});
