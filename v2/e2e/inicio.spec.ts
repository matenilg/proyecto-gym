// La app abre, prepara la base de datos en el navegador y es instalable (manifiesto).
import { expect, test } from "@playwright/test";

test("abre y carga tus ejercicios en la base del navegador", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "🔨 Fornnido v2" })).toBeVisible();
  const resumen = page.getByTestId("resumen");
  await expect(resumen).toHaveText(/^\d+ ejercicios · 0 series guardadas$/);
  const cantidad = Number((await resumen.textContent())?.split(" ")[0]);
  expect(cantidad).toBeGreaterThan(400); // tus 38 + la base grande
});

test("es instalable: tiene manifiesto con nombre e íconos", async ({ page, request }) => {
  await page.goto("/");
  const enlace = await page.locator('link[rel="manifest"]').getAttribute("href");
  expect(enlace).toBeTruthy();
  const manifiesto = await (await request.get(enlace as string)).json();
  expect(manifiesto.name).toBe("Fornnido");
  expect(manifiesto.icons).toHaveLength(3);
});
