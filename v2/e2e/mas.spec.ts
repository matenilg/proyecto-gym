// Pestaña Más: peso corporal y confirmación al restaurar.
import { expect, test } from "@playwright/test";
import { abrir, irA, RESPALDO_V1, restaurarRespaldoV1 } from "./ayuda";

test("restaurar pide confirmación: sin marcarla no se puede, y cancelar no toca los datos", async ({ page }) => {
  await abrir(page);
  await irA(page, "Más");
  const elegir = page.getByText("Restaurar respaldo").locator("input");
  const restaurar = page.getByRole("button", { name: "Restaurar", exact: true });
  await elegir.setInputFiles(RESPALDO_V1);
  await expect(restaurar).toBeDisabled();
  await page.getByRole("button", { name: "Cancelar" }).click();
  await expect(restaurar).toHaveCount(0);
  await expect(page.getByTestId("resumen")).toContainText("· 0 series");

  await elegir.setInputFiles(RESPALDO_V1); // el mismo archivo otra vez
  await expect(restaurar).toBeDisabled(); // la confirmación no queda marcada de antes
});

test("peso corporal: guardar, reemplazar el del mismo día, ver el cambio y borrar", async ({ page }) => {
  await abrir(page);
  await irA(page, "Más");
  const seccion = page.getByRole("region", { name: "Peso corporal" });
  const fecha = seccion.getByLabel("Fecha");
  const peso = seccion.getByLabel("Peso (kg)");
  const guardar = seccion.getByRole("button", { name: "Guardar peso" });
  await expect(seccion).toContainText("Todavía no hay registros.");

  await guardar.click(); // vacío
  await expect(seccion.getByRole("status")).toHaveText("Escribe un peso entre 20 y 300 kg.");

  await fecha.fill("2026-12-01");
  await peso.fill("63.8");
  await guardar.click();
  await expect(seccion).toContainText("Último: 63,8 kg (01/12/2026)");

  await fecha.fill("2026-12-20");
  await expect(peso).toHaveValue("63.8"); // parte con el último
  await peso.fill("70");
  await guardar.click();
  await expect(seccion).toContainText("Último: 70 kg (20/12/2026)");
  await peso.fill("64.2");
  await guardar.click();
  await expect(seccion).toContainText("Último: 64,2 kg (20/12/2026)");
  await expect(seccion).toContainText("+0,4 kg desde el 01/12/2026");

  await page.reload();
  await irA(page, "Más");
  await expect(seccion).toContainText("Último: 64,2 kg (20/12/2026)");
  await fecha.fill("2026-12-20");
  await seccion.getByRole("button", { name: "Borrar el del 20/12/2026" }).click();
  await expect(seccion).toContainText("Último: 63,8 kg (01/12/2026)");
});

test("al restaurar un respaldo, el peso corporal que se ve es el del respaldo", async ({ page }) => {
  await abrir(page);
  await irA(page, "Más");
  const seccion = page.getByRole("region", { name: "Peso corporal" });
  await seccion.getByLabel("Fecha").fill("2026-12-27");
  await seccion.getByLabel("Peso (kg)").fill("99");
  await seccion.getByRole("button", { name: "Guardar peso" }).click();
  await expect(seccion).toContainText("Último: 99 kg");
  await restaurarRespaldoV1(page);
  await expect(seccion).not.toContainText("99 kg");
});
