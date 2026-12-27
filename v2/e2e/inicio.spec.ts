// La app abre, muestra una sugerencia calculada con la lógica traducida y es instalable (manifiesto).
import { expect, test } from "@playwright/test";

test("abre y muestra la sugerencia", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "🔨 Fornnido v2" })).toBeVisible();
  await expect(page.getByText("subir: 65 kg")).toBeVisible();
});

test("es instalable: tiene manifiesto con nombre e íconos", async ({ page, request }) => {
  await page.goto("/");
  const enlace = await page.locator('link[rel="manifest"]').getAttribute("href");
  expect(enlace).toBeTruthy();
  const manifiesto = await (await request.get(enlace as string)).json();
  expect(manifiesto.name).toBe("Fornnido");
  expect(manifiesto.icons).toHaveLength(3);
});
