// Sin internet: después de la primera visita, la app (y la base de datos) abre aunque no haya señal.
import { expect, test } from "@playwright/test";
import { abrir, irA } from "./ayuda";

test("después de la primera visita, abre sin internet y la base responde", async ({ page, context }) => {
  await abrir(page);

  // Espera a que el service worker termine de guardar todo (queda «activo»).
  await page.evaluate(() => navigator.serviceWorker.ready);

  // Lo que la base necesita para arrancar tiene que estar guardado: el motor de SQLite (.wasm) y el worker.
  const guardados: string[] = await page.evaluate(async () => {
    const urls: string[] = [];
    for (const nombre of await caches.keys()) {
      for (const pedido of await (await caches.open(nombre)).keys()) urls.push(pedido.url);
    }
    return urls;
  });
  expect(guardados.some((url) => url.endsWith(".wasm"))).toBe(true);
  expect(guardados.some((url) => /trabajador.*\.js$/.test(url))).toBe(true);
  expect(guardados.every((url) => url.includes("/v2/"))).toBe(true); // todo dentro de su carpeta

  await context.setOffline(true);
  await page.reload();
  await expect(page.locator("[aria-haspopup=dialog]")).toBeVisible(); // la base cargó: hay ejercicios
  await irA(page, "Más");
  await expect(page.getByTestId("resumen")).toHaveText(/^102 ejercicios/);
});
