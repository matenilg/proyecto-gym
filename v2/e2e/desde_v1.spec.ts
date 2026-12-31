// Traer los datos de la v1 sin archivo: la v2 lee la base que stlite dejó en IndexedDB (mismo dominio).
import { readFileSync } from "node:fs";
import { expect, type Page, test } from "@playwright/test";
import { abrir, irA, RESPALDO_V1 } from "./ayuda";

/** Deja en IndexedDB lo mismo que la v1 en el teléfono: base "/mnt", almacén "FILE_DATA", entrada "/mnt/gym.db". */
async function simularLaV1(page: Page, bytes: number[]) {
  await page.evaluate(async (contenido) => {
    const bd = await new Promise<IDBDatabase>((resolver, rechazar) => {
      const pedido = indexedDB.open("/mnt", 21);
      pedido.onupgradeneeded = () => pedido.result.createObjectStore("FILE_DATA").createIndex("timestamp", "timestamp");
      pedido.onsuccess = () => resolver(pedido.result);
      pedido.onerror = () => rechazar(pedido.error);
    });
    await new Promise((resolver, rechazar) => {
      const tx = bd.transaction("FILE_DATA", "readwrite");
      tx.objectStore("FILE_DATA").put(
        { timestamp: new Date(), mode: 33206, contents: new Uint8Array(contenido) },
        "/mnt/gym.db",
      );
      tx.oncomplete = resolver;
      tx.onerror = () => rechazar(tx.error);
    });
    bd.close();
  }, bytes);
}

const basesIndexedDB = (page: Page) => page.evaluate(async () => (await indexedDB.databases()).map((b) => b.name));

test("trae los datos de la v1: muestra qué trae, pide confirmar y quedan en la v2", async ({ page }) => {
  await abrir(page);
  await simularLaV1(page, [...readFileSync(RESPALDO_V1)]);
  await irA(page, "Más");
  await expect(page.getByTestId("resumen")).toHaveText(/· 0 series guardadas$/);

  await page.getByRole("button", { name: "📲 Traer datos de la v1" }).click();
  const confirmar = page.getByRole("group", { name: "Confirmar restauración" });
  await expect(confirmar).toContainText("Vas a restaurar los datos de la v1 (5 series, la última del 26/12/2026).");
  await expect(confirmar.getByRole("button", { name: "Restaurar", exact: true })).toBeDisabled();
  await page.getByRole("checkbox", { name: "Entiendo que reemplaza mis datos actuales" }).check();
  await confirmar.getByRole("button", { name: "Restaurar", exact: true }).click();

  await expect(page.getByRole("status")).toHaveText("✅ Datos de la v1 traídos.");
  await expect(page.getByTestId("resumen")).toHaveText(/· 5 series guardadas$/);
  await page.reload(); // quedaron en la base de la v2, no solo en pantalla
  await irA(page, "Más");
  await expect(page.getByTestId("resumen")).toHaveText(/· 5 series guardadas$/);
});

test("sin la v1 en este navegador, lo avisa y no crea nada en IndexedDB", async ({ page }) => {
  await abrir(page);
  await irA(page, "Más");
  await page.getByRole("button", { name: "📲 Traer datos de la v1" }).click();
  await expect(page.getByRole("status")).toHaveText(
    "No encontré datos de la v1 en este navegador. Descarga un respaldo en la v1 y restáuralo aquí.",
  );
  await expect(page.getByRole("group", { name: "Confirmar restauración" })).toHaveCount(0);
  expect(await basesIndexedDB(page)).not.toContain("/mnt");
});
