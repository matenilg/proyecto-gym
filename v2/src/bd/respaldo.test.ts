// Mismos casos que v1/tests/test_respaldo.py (la parte que no depende de archivos del PC).
import { expect, test } from "vitest";
import { cargarConfiguracion } from "./carga";
import { baseVacia, sqlite3 } from "./enMemoria";
import { esRespaldoValido, nombreArchivo } from "./respaldo";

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
