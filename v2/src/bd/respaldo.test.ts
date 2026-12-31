// Mismos casos que v1/tests/test_respaldo.py (la parte que no depende de archivos del PC).
import { expect, test } from "vitest";
import { cargarConfiguracion } from "./carga";
import { baseVacia, sqlite3 } from "./enMemoria";
import { esRespaldoValido, nombreArchivo, resumirRespaldo } from "./respaldo";

test("una base de la app es un respaldo válido", () => {
  const bd = baseVacia();
  cargarConfiguracion(bd);
  expect(esRespaldoValido(sqlite3, sqlite3.capi.sqlite3_js_db_export(bd))).toBe(true);
  bd.close();
});
test("rechaza un archivo que no es SQLite", () => {
  expect(esRespaldoValido(sqlite3, new TextEncoder().encode("hola, no soy una base"))).toBe(false);
});
test("rechaza un archivo con la firma pero dañado", () => {
  const datos = new Uint8Array(4096);
  datos.set(new TextEncoder().encode("SQLite format 3\u0000"));
  expect(esRespaldoValido(sqlite3, datos)).toBe(false);
});
test("rechaza una base SQLite de otra app", () => {
  const otra = baseVacia();
  otra.exec("CREATE TABLE contactos (nombre TEXT)");
  expect(esRespaldoValido(sqlite3, sqlite3.capi.sqlite3_js_db_export(otra))).toBe(false);
  otra.close();
});
test("nombre del archivo", () => expect(nombreArchivo("2026-12-26")).toBe("gym_respaldo_2026-12-26.db"));

// Lo que se muestra antes de traer los datos de la v1: cuántas series y de qué fecha es la última.
test("resumen de un respaldo con series", () => {
  const bd = baseVacia();
  cargarConfiguracion(bd);
  const ejercicio = Number(bd.selectValue("SELECT id FROM ejercicios LIMIT 1"));
  bd.exec("INSERT INTO sesiones (id, fecha) VALUES (1, '2026-12-22'), (2, '2026-12-29')");
  const serie =
    "INSERT INTO series (sesion_id, ejercicio_id, orden, peso_kg, repeticiones, rir) VALUES (?, ?, ?, 60, 10, 2)";
  for (const [sesion, orden] of [
    [1, 1],
    [2, 1],
    [2, 2],
  ])
    bd.exec(serie, { bind: [sesion, ejercicio, orden] });
  expect(resumirRespaldo(sqlite3, sqlite3.capi.sqlite3_js_db_export(bd))).toEqual({
    series: 3,
    ultimaFecha: "2026-12-29",
  });
  bd.close();
});
test("resumen de un respaldo sin series", () => {
  const bd = baseVacia();
  cargarConfiguracion(bd);
  bd.exec("INSERT INTO sesiones (fecha) VALUES ('2026-12-30')"); // una sesión vacía no cuenta como «última»
  expect(resumirRespaldo(sqlite3, sqlite3.capi.sqlite3_js_db_export(bd))).toEqual({ series: 0, ultimaFecha: null });
  bd.close();
});
test("resumen de algo que no es un respaldo", () => {
  expect(resumirRespaldo(sqlite3, new TextEncoder().encode("hola"))).toBeNull();
});
