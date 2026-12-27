// La base de datos en un navegador de verdad: guardar en el teléfono (OPFS), respaldo de ida y vuelta con la v1.
import { readFileSync, writeFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const RESPALDO_V1 = "e2e/datos/respaldo_v1.db"; // generado por v1/herramientas/generar_respaldo_de_prueba.py

async function abrir(page: import("@playwright/test").Page) {
  await page.goto("/");
  await expect(page.getByTestId("resumen")).toHaveText(/ejercicios/);
}

test("restaura un respaldo de la v1 y los datos sobreviven a recargar la página", async ({ page }) => {
  await abrir(page);
  await page.getByText("Restaurar respaldo").locator("input").setInputFiles(RESPALDO_V1);
  await expect(page.getByRole("status")).toHaveText("✅ Respaldo restaurado.");
  await expect(page.getByTestId("resumen")).toContainText("· 5 series guardadas");

  await page.reload(); // como cerrar y volver a abrir la app
  await expect(page.getByTestId("resumen")).toContainText("· 5 series guardadas");
});

test("descarga un respaldo que es un archivo SQLite", async ({ page }, info) => {
  await abrir(page);
  await page.getByText("Restaurar respaldo").locator("input").setInputFiles(RESPALDO_V1);
  await expect(page.getByTestId("resumen")).toContainText("· 5 series");

  const descarga = page.waitForEvent("download");
  await page.getByRole("button", { name: "Descargar respaldo" }).click();
  const archivo = await descarga;
  expect(archivo.suggestedFilename()).toMatch(/^gym_respaldo_\d{4}-\d{2}-\d{2}\.db$/);
  const datos = readFileSync(await archivo.path());
  expect(datos.subarray(0, 16).toString("latin1")).toBe("SQLite format 3\u0000");
  // Queda guardado para comprobar que la v1 también lo abre (ver PROYECTO.md).
  writeFileSync(info.outputPath("respaldo_v2.db"), datos);
});

test("rechaza un archivo que no es un respaldo", async ({ page }) => {
  await abrir(page);
  await page
    .getByText("Restaurar respaldo")
    .locator("input")
    .setInputFiles({ name: "notas.db", mimeType: "application/octet-stream", buffer: Buffer.from("hola") });
  await expect(page.getByRole("status")).toHaveText("❌ El archivo no es un respaldo válido de esta app.");
  await expect(page.getByTestId("resumen")).toContainText("· 0 series");
});

test("avisa si la app ya está abierta en otra pestaña", async ({ page, context }) => {
  await abrir(page);
  const otra = await context.newPage();
  await otra.goto("/");
  await expect(otra.getByRole("alert")).toContainText("ya está abierta en otra pestaña");
});
