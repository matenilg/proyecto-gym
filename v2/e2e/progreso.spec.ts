// Pestaña Progreso: gráficos por ejercicio con los datos de un respaldo de la v1.
import { expect, test } from "@playwright/test";
import { abrir, elegirEjercicio, irA, restaurarRespaldoV1 } from "./ayuda";

test("muestra los tres gráficos, el detalle al tocar y la tabla", async ({ page }) => {
  await abrir(page);
  await restaurarRespaldoV1(page); // banca: 22/12 y 26/12 de 2026 (65×8 RIR 2, 65×7 RIR 1)
  await irA(page, "Progreso");
  await elegirEjercicio(page, "press de banca", "Press de banca");

  const peso = page.getByRole("region", { name: "Peso", exact: true });
  await expect(peso).toContainText("26/12/2026: 65 kg"); // parte en la última sesión
  await expect(peso.locator("circle")).toHaveCount(2);
  await expect(page.getByRole("region", { name: "Repeticiones totales" })).toContainText("26/12/2026: 15");
  await expect(page.getByRole("region", { name: "1RM estimado" })).toContainText("86,67 kg"); // 65 x (1 + 10/30)

  await peso.getByRole("slider").tap({ position: { x: 50, y: 90 } }); // cerca del primer punto, no encima
  await expect(peso).toContainText("22/12/2026");
  await peso.getByRole("slider").press("ArrowRight");
  await expect(peso).toContainText("26/12/2026");

  await page.getByRole("button", { name: "Ver como tabla" }).click();
  await expect(page.getByRole("row").nth(1)).toHaveText(/26\/12\/2026\s*65\s*15\s*86,67/); // la más reciente arriba

  // Nada se sale del ancho del teléfono.
  const sobra = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  expect(sobra).toBeLessThanOrEqual(0);
});

test("sin sesiones avisa, y mirar otro ejercicio no cambia el de Registrar", async ({ page }) => {
  await abrir(page);
  await elegirEjercicio(page, "press de banca", "Press de banca");
  await irA(page, "Progreso");
  await expect(page.locator("[aria-haspopup=dialog]")).toHaveText(/^Press de banca/);
  await expect(page.getByText("Se necesitan al menos 2")).toBeVisible();
  await elegirEjercicio(page, "pull-up", "Pull-up");
  await irA(page, "Registrar");
  await expect(page.locator("[aria-haspopup=dialog]")).toHaveText(/^Press de banca/);
});

test("respeta «Mostrar pesos en» lb", async ({ page }) => {
  await abrir(page);
  await restaurarRespaldoV1(page);
  await page.getByRole("radiogroup", { name: "Mostrar pesos en" }).getByRole("radio", { name: "lb" }).click();
  await irA(page, "Progreso");
  await elegirEjercicio(page, "press de banca", "Press de banca");
  await expect(page.getByRole("region", { name: "Peso", exact: true })).toContainText("143,3 lb");
});
