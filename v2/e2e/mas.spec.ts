// Pestaña Más: peso corporal, importar notas, opciones del ejercicio, agregar ejercicio y confirmación al restaurar.
import { expect, test } from "@playwright/test";
import { abrir, elegirEjercicio, irA, RESPALDO_V1, restaurarRespaldoV1 } from "./ayuda";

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

test("peso corporal: el gráfico aparece desde 2 registros, muestra el valor al tocar y sigue los cambios", async ({
  page,
}) => {
  await abrir(page);
  await irA(page, "Más");
  const seccion = page.getByRole("region", { name: "Peso corporal" });
  const grafico = page.getByRole("region", { name: "Evolución del peso" });
  const registrar = async (fecha: string, peso: string) => {
    await seccion.getByLabel("Fecha").fill(fecha);
    await seccion.getByLabel("Peso (kg)").fill(peso);
    await seccion.getByRole("button", { name: "Guardar peso" }).click();
    await expect(seccion.getByRole("status")).toContainText("guardado");
  };

  await registrar("2026-12-01", "63.8");
  await expect(grafico).toHaveCount(0); // con uno solo no hay evolución
  await registrar("2026-12-20", "64.2");
  await expect(grafico.locator("circle")).toHaveCount(2);
  await expect(grafico).toContainText("20/12/2026: 64,2 kg"); // parte en el último

  const puntos = grafico.getByRole("slider", { name: "Evolución del peso: registro" });
  await puntos.tap({ position: { x: 50, y: 90 } }); // cerca del primer punto, no encima
  await expect(grafico).toContainText("01/12/2026: 63,8 kg");

  // Nada se sale del ancho del teléfono.
  const sobra = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  expect(sobra).toBeLessThanOrEqual(0);

  await seccion.getByRole("button", { name: "Borrar el del 20/12/2026" }).click();
  await expect(grafico).toHaveCount(0);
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

test("importar desde notas: muestra errores por línea, importa y no duplica", async ({ page }) => {
  await abrir(page);
  await irA(page, "Más");
  const seccion = page.getByRole("region", { name: "Importar desde notas" });
  const texto = seccion.getByLabel("Texto de la nota");
  const importar = seccion.getByRole("button", { name: /^Importar/ });

  await texto.fill("22/12/2026\nBanca 60x10, 60x9@1\nInventado 20x10");
  await expect(seccion.getByRole("list", { name: "Líneas con error" })).toContainText(
    "Línea 3: «Inventado 20x10». No reconozco el ejercicio 'Inventado'.",
  );
  await expect(importar).toHaveCount(0); // con errores no se puede importar

  const nota = "22/12/2026\nPress de banca 60x10, 60x9@1\nCurl bayesiano 20x12x3";
  await texto.fill(nota);
  const vista = seccion.getByRole("list", { name: "Lo que se va a importar" }).getByRole("listitem");
  await expect(vista.nth(0)).toContainText("Press de banca 22/12/2026");
  await expect(vista.nth(0)).toContainText("60 kg × 10/9 · RIR 2/1 (RIR 2 asumido)");
  await expect(vista.nth(1)).toContainText("20 lb × 12/12/12"); // en la unidad del ejercicio
  await importar.click();
  await expect(seccion.getByRole("status")).toHaveText("Importados: 2 ✅");
  await expect(texto).toHaveValue("");
  await expect(page.getByTestId("resumen")).toContainText("· 5 series");

  await texto.fill(nota); // otra vez lo mismo
  await importar.click();
  await expect(seccion.getByRole("status")).toHaveText("Importados: 0 ✅ · Omitidos (ya estaban ese día): 2");
  await expect(page.getByTestId("resumen")).toContainText("· 5 series");
});

test("opciones del ejercicio: el salto y el modo cambian Registrar, y se puede volver al original", async ({
  page,
}) => {
  await abrir(page);
  await elegirEjercicio(page, "press de banca", "Press de banca");
  await irA(page, "Más");
  const seccion = page.getByRole("region", { name: "Opciones del ejercicio" });
  await expect(seccion.locator("[aria-haspopup=dialog]")).toHaveText(/^Press de banca/); // el último usado
  const salto = seccion.getByLabel(/^Salto/);
  const guardar = seccion.getByRole("button", { name: "Guardar salto" });
  await expect(salto).toHaveValue("5");
  await expect(guardar).toBeDisabled(); // sin cambios
  await salto.fill("0");
  await expect(guardar).toBeDisabled();
  await salto.fill("2.5");
  await guardar.click();
  await expect(seccion.getByRole("status")).toHaveText("Salto: 2,5 kg ✅");
  await seccion.getByRole("radio", { name: "Fuerza" }).click();
  await expect(seccion).toContainText("Rango actual: 3–6 reps");

  await irA(page, "Registrar");
  await expect(page.getByText("Fuerza · 3–6 reps")).toBeVisible();
  await page.getByRole("button", { name: "Subir peso" }).click();
  await expect(page.getByRole("spinbutton", { name: "peso", exact: true })).toHaveValue("2.5");

  await irA(page, "Más");
  await seccion.getByRole("button", { name: "Volver al original (5 kg)" }).click();
  await expect(salto).toHaveValue("5");
  await seccion.getByRole("radio", { name: "Hipertrofia" }).click();
  await expect(seccion).toContainText("Rango actual: 6–10 reps");

  await elegirEjercicio(page, "curl bayesiano", "Curl bayesiano"); // en libras
  await expect(salto).toHaveValue("10");
  await irA(page, "Registrar"); // elegir en Opciones no cambia el de Registrar
  await expect(page.locator("[aria-haspopup=dialog]")).toHaveText(/^Press de banca/);
});

test("agregar ejercicio: valida, queda provisional, se propone con su rango original y se borra confirmando", async ({
  page,
}) => {
  await abrir(page);
  await irA(page, "Más");
  const seccion = page.getByRole("region", { name: "Agregar ejercicio" });
  await seccion.getByText("Agregar ejercicio a mano").click();
  const agregar = seccion.getByRole("button", { name: "Agregar", exact: true });
  await seccion.getByLabel("Nombre").fill("press de BANCA");
  await seccion.getByLabel("Video de YouTube").fill("https://example.com/video");
  await agregar.click();
  await expect(seccion.getByRole("alert")).toContainText("Ya existe «Press de banca».");
  await expect(seccion.getByRole("alert")).toContainText("El video debe ser un link de YouTube.");

  await seccion.getByLabel("Nombre").fill("Remo Meadows");
  await seccion.getByLabel("Video de YouTube").fill("https://youtu.be/pLWGR3sMz2c?si=abc");
  await seccion.getByLabel("Equipo").selectOption("Mancuernas");
  await expect(seccion.getByRole("radio", { name: "Dos" })).toBeChecked(); // solo aparece con mancuernas
  await agregar.click();
  await expect(seccion.getByRole("status")).toHaveText("«Remo Meadows» agregado ✅ Ya puedes registrarlo.");
  await expect(page.getByTestId("resumen")).toContainText("103 ejercicios");

  // En modo fuerza usa 3–6, pero se propone con 8–12: es el que calza en configuracion.py.
  await elegirEjercicio(page, "meadows", "🆕 Remo Meadows");
  const opciones = page.getByRole("region", { name: "Opciones del ejercicio" });
  await opciones.getByRole("radio", { name: "Fuerza" }).click();
  await expect(opciones).toContainText("Rango actual: 3–6 reps");
  const link = await seccion.getByRole("link", { name: "Proponer" }).getAttribute("href");
  const url = new URL(link as string);
  expect(url.searchParams.get("title")).toBe("Nuevo ejercicio: Remo Meadows");
  expect(url.searchParams.get("body")).toContain('"rep_min": 8, "rep_max": 12, "incremento_kg": INC_MANCUERNA');

  await seccion.getByRole("button", { name: "Borrar" }).click();
  await seccion.getByRole("button", { name: "Cancelar" }).click();
  await expect(seccion.getByRole("listitem", { name: "Remo Meadows" })).toHaveCount(1);
  await seccion.getByRole("button", { name: "Borrar" }).click();
  await seccion.getByRole("button", { name: "Sí, borrar" }).click();
  await expect(page.getByTestId("resumen")).toContainText("102 ejercicios");
});
