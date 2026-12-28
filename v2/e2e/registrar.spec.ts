// Pestaña Registrar: elegir ejercicio, ver la sugerencia y guardar series, como en el gym.
import { expect, test } from "@playwright/test";
import { abrir, elegirEjercicio, irA, restaurarRespaldoV1 } from "./ayuda";

const serieDelDia = (page: import("@playwright/test").Page) =>
  page.getByRole("region", { name: "Series del día" }).getByRole("listitem");

test("primera vez: guarda series y las recuerda al volver a abrir", async ({ page }) => {
  await abrir(page);
  await elegirEjercicio(page, "banca", "Press de banca");
  await expect(page.getByRole("region", { name: "Sugerencia" })).toContainText("Primera vez");

  await page.getByRole("spinbutton", { name: "peso", exact: true }).fill("60");
  await page.getByRole("spinbutton", { name: "repeticiones", exact: true }).fill("10");
  await page.getByRole("radiogroup", { name: "RIR" }).getByRole("radio", { name: "1" }).click();
  await page.getByRole("button", { name: "GUARDAR SERIE" }).click();
  await expect(page.getByRole("status")).toHaveText("Serie guardada ✅");
  await expect(serieDelDia(page)).toHaveText(["60 kg × 10 RIR 1"]);

  // La segunda serie parte con los mismos valores: solo hay que tocar guardar.
  await page.getByRole("button", { name: "GUARDAR SERIE" }).click();
  await expect(serieDelDia(page)).toHaveCount(2);

  await page.reload(); // abre en el último ejercicio usado, con las series del día
  await expect(page.locator("[aria-haspopup=dialog]")).toHaveText(/^Press de banca/);
  await expect(serieDelDia(page)).toHaveText(["60 kg × 10 RIR 1", "60 kg × 10 RIR 1"]);

  await page.getByRole("button", { name: "Borrar última" }).click();
  await expect(serieDelDia(page)).toHaveCount(1);
});

test("con historial de la v1: muestra la sugerencia y la última vez con año", async ({ page }) => {
  await abrir(page);
  await restaurarRespaldoV1(page); // banca: 26/12/2026 → 65×8 RIR 2, 65×7 RIR 1 (rango 6–10)
  await irA(page, "Registrar");
  await elegirEjercicio(page, "press de banca", "Press de banca");
  const sugerencia = page.getByRole("region", { name: "Sugerencia" });
  await expect(sugerencia.getByRole("heading")).toHaveText("➡️ MANTENER: 65 kg");
  await expect(sugerencia).toContainText("Última vez (26/12/2026): 65 kg × 8/7");
  // El formulario parte con el peso sugerido; − y + saltan 5 kg (barra).
  const peso = page.getByRole("spinbutton", { name: "peso", exact: true });
  await expect(peso).toHaveValue("65");
  await page.getByRole("button", { name: "Subir peso" }).click();
  await expect(peso).toHaveValue("70");
});

test("registrar un día atrasado muestra el aviso con la fecha completa", async ({ page }) => {
  await abrir(page);
  await restaurarRespaldoV1(page);
  await irA(page, "Registrar");
  await elegirEjercicio(page, "press de banca", "Press de banca");
  await page.getByLabel("Fecha").fill("2026-12-22");
  await expect(page.getByRole("note")).toContainText("Registrando el 22/12/2026");
  await expect(serieDelDia(page)).toHaveCount(3); // las 3 series de ese día
  await page.getByRole("button", { name: "Volver a hoy" }).click();
  await expect(page.getByRole("note")).toHaveCount(0);
});

test("el filtro del día cambia la lista y el buscador encuentra sin tildes", async ({ page }) => {
  await abrir(page);
  await page.getByRole("group", { name: "Tipo de día" }).getByRole("button", { name: "Lower" }).click();
  await page.locator("[aria-haspopup=dialog]").click();
  await page.getByRole("searchbox", { name: "Buscar ejercicio" }).fill("bulgara");
  const lista = page.getByRole("dialog").getByRole("button");
  await expect(lista.filter({ hasText: "Sentadilla búlgara" }).first()).toBeVisible();
  await page.getByRole("searchbox", { name: "Buscar ejercicio" }).fill("curl nordico");
  await expect(lista.filter({ hasText: "Curl nórdico" })).toHaveCount(1);
  await page.getByRole("searchbox", { name: "Buscar ejercicio" }).fill("press de banca");
  await expect(page.getByRole("dialog")).toContainText("Ningún ejercicio coincide"); // banca es Upper
});
