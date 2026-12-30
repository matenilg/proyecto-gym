// Pasos comunes de las pruebas en navegador.
import { expect, type Page } from "@playwright/test";

export const RESPALDO_V1 = "e2e/datos/respaldo_v1.db"; // generado por v1/herramientas/generar_respaldo_de_prueba.py

/** Abre la app y espera a que la base esté lista (aparece el selector de ejercicio). */
export async function abrir(page: Page) {
  await page.goto("./");
  await expect(page.locator("[aria-haspopup=dialog]")).toBeVisible();
}

export async function irA(page: Page, pestana: "Registrar" | "Progreso" | "Más") {
  await page.getByRole("navigation", { name: "Secciones" }).getByRole("button", { name: pestana }).click();
}

/** Restaura el respaldo de prueba de la v1 (5 series de banca: 22/12 y 26/12 de 2026). */
export async function restaurarRespaldoV1(page: Page) {
  await irA(page, "Más");
  await page.getByText("Restaurar respaldo").locator("input").setInputFiles(RESPALDO_V1);
  await page.getByRole("checkbox", { name: "Entiendo que reemplaza mis datos actuales" }).check();
  await page.getByRole("button", { name: "Restaurar", exact: true }).click();
  await expect(page.getByRole("status")).toHaveText("✅ Respaldo restaurado.");
}

export async function elegirEjercicio(page: Page, buscar: string, nombre: string) {
  await page.locator("[aria-haspopup=dialog]").click();
  await page.getByRole("searchbox", { name: "Buscar ejercicio" }).fill(buscar);
  await page.getByRole("dialog").getByRole("button", { name: nombre, exact: true }).click();
  await expect(page.locator("[aria-haspopup=dialog]")).toHaveText(new RegExp(`^${nombre}`));
}
