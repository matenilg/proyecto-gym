// Playwright: pruebas en un navegador de verdad, simulando un teléfono (pantalla y toque).
// En el PC (Windows) usa el Edge instalado, sin descargar otro navegador. En GitHub Actions usa el Chromium
// que instala el flujo, y en la nube de Claude el que ya viene en la máquina (su red bloquea la descarga).
import { existsSync } from "node:fs";
import { defineConfig, devices } from "@playwright/test";

const enGitHub = Boolean(process.env.CI);
const conEdge = process.platform === "win32" && !enGitHub;
const chromiumDeLaNube = "/opt/pw-browsers/chromium";
const enLaNube = !enGitHub && existsSync(chromiumDeLaNube);

export default defineConfig({
  testDir: "e2e",
  forbidOnly: enGitHub,
  retries: enGitHub ? 1 : 0,
  use: {
    ...devices["Pixel 7"],
    channel: conEdge ? "msedge" : undefined,
    launchOptions: enLaNube ? { executablePath: chromiumDeLaNube } : {},
    baseURL: "http://localhost:4173/v2/", // la misma carpeta que en GitHub Pages; las pruebas abren "./"
  },
  webServer: {
    command: "npm run build && npx vite preview --base /v2/ --port 4173 --strictPort",
    url: "http://localhost:4173/v2/",
    reuseExistingServer: !enGitHub,
    timeout: 120_000,
  },
});
