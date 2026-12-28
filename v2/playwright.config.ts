// Playwright: pruebas en un navegador de verdad, simulando un teléfono (pantalla y toque).
// En el PC (Windows) usa el Edge instalado, sin descargar otro navegador. En GitHub Actions y en la nube de
// Claude (Linux) usa Chromium, que instala nube/preparar.sh o el flujo de GitHub.
import { defineConfig, devices } from "@playwright/test";

const enGitHub = Boolean(process.env.CI);
const conEdge = process.platform === "win32" && !enGitHub;

export default defineConfig({
  testDir: "e2e",
  forbidOnly: enGitHub,
  retries: enGitHub ? 1 : 0,
  use: {
    ...devices["Pixel 7"],
    channel: conEdge ? "msedge" : undefined,
    baseURL: "http://localhost:4173",
  },
  webServer: {
    command: "npm run build && npx vite preview --port 4173 --strictPort",
    url: "http://localhost:4173",
    reuseExistingServer: !enGitHub,
    timeout: 120_000,
  },
});
