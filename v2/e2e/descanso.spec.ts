// Calentamiento y temporizador de descanso. El reloj del navegador se adelanta con page.clock (sin esperar 3 min).
import { expect, test } from "@playwright/test";
import { abrir, elegirEjercicio, irA, restaurarRespaldoV1 } from "./ayuda";

test("guardar una serie parte el descanso del modo; al terminar vibra una vez y se puede cerrar", async ({ page }) => {
  await page.clock.install();
  await page.addInitScript(() => {
    // Anotar las vibraciones (en Edge de escritorio no vibra nada).
    const w = window as unknown as { vibraciones: number[][] };
    w.vibraciones = [];
    navigator.vibrate = (patron) => {
      w.vibraciones.push([patron].flat() as number[]);
      return true;
    };
  });
  await abrir(page);
  await elegirEjercicio(page, "press de banca", "Press de banca"); // compuesto: 3 min
  await page.getByRole("spinbutton", { name: "peso", exact: true }).fill("60");
  await page.getByRole("button", { name: "GUARDAR SERIE" }).click();

  const descanso = page.getByRole("region", { name: "Descanso" });
  await expect(descanso.getByRole("timer")).toHaveText("3:00");
  await page.getByRole("button", { name: "−30 s" }).click();
  await expect(descanso.getByRole("timer")).toHaveText("2:30");

  await page.reload(); // la cuenta sigue: no se reinicia
  await expect(descanso.getByRole("timer")).toHaveText(/^2:(29|30)$/);

  await page.clock.runFor(151_000);
  await expect(descanso).toContainText("¡A la siguiente serie!");
  await expect(descanso.getByRole("timer")).toHaveText("0:00");
  await page.clock.runFor(2_000);
  expect(await page.evaluate(() => (window as unknown as { vibraciones: number[][] }).vibraciones)).toHaveLength(1);

  await descanso.getByRole("button", { name: "Cerrar" }).click();
  await expect(descanso).toHaveCount(0);
});

test("el calentamiento sugiere series hacia el peso de trabajo y cada una parte un descanso corto", async ({
  page,
}) => {
  await page.clock.install();
  await abrir(page);
  await restaurarRespaldoV1(page); // banca: sugerencia 65 kg
  await irA(page, "Registrar");
  await elegirEjercicio(page, "press de banca", "Press de banca");
  const calentamiento = page.getByRole("region", { name: "Calentamiento" });
  const series = calentamiento.getByRole("button");
  await expect(series).toHaveText(["25 kg × 6", "50 kg × 6"]); // 40 % y 80 % de 65, redondeado a 5 kg (igual que la v1)

  await series.nth(0).click();
  await expect(series.nth(0)).toHaveAttribute("aria-pressed", "true");
  await expect(page.getByRole("region", { name: "Descanso" }).getByRole("timer")).toHaveText("1:00");
  await series.nth(1).click(); // la última: descanso antes de la serie de trabajo
  await expect(page.getByRole("region", { name: "Descanso" }).getByRole("timer")).toHaveText("1:30");

  // Después de la primera serie de trabajo ya no se muestra.
  await page.getByRole("button", { name: "GUARDAR SERIE" }).click();
  await expect(calentamiento).toHaveCount(0);
});
