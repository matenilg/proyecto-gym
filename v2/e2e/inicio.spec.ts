// La app abre en Registrar, prepara la base de datos en el navegador y es instalable (manifiesto).
import { expect, test } from "@playwright/test";
import { abrir, irA } from "./ayuda";

test("abre en Registrar con la fecha de hoy (con año) y tus ejercicios cargados", async ({ page }) => {
  await abrir(page);
  await expect(page.getByRole("heading", { name: "🔨 Fornnido" })).toBeVisible();
  await expect(page.locator("header .fecha span")).toHaveText(/^Hoy \d{2}\/\d{2}\/\d{4}$/);
  await irA(page, "Más");
  const resumen = page.getByTestId("resumen");
  await expect(resumen).toHaveText(/^\d+ ejercicios · 0 series guardadas$/);
  expect(Number((await resumen.textContent())?.split(" ")[0])).toBeGreaterThan(400); // tus 38 + la base
});

test("es instalable: tiene manifiesto con nombre e íconos", async ({ page, request }) => {
  await page.goto("/");
  const enlace = await page.locator('link[rel="manifest"]').getAttribute("href");
  expect(enlace).toBeTruthy();
  const manifiesto = await (await request.get(enlace as string)).json();
  expect(manifiesto.name).toBe("Fornnido");
  expect(manifiesto.icons).toHaveLength(3);
});
