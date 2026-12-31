// Respaldo de la base: validar un archivo antes de restaurarlo. Traducción de v1/respaldo.py.
// Importante en el teléfono: los datos viven en el almacenamiento del navegador. Sin respaldo, si se
// borran los datos de Chrome se pierde todo.
import type { Sqlite3Static } from "@sqlite.org/sqlite-wasm";

export const TABLAS_REQUERIDAS = ["modos", "ejercicios", "sesiones", "series"];
const FIRMA = "SQLite format 3\u0000"; // los primeros 16 bytes de todo archivo SQLite

/** El mismo nombre que la v1: un respaldo de una versión se reconoce en la otra. */
export function nombreArchivo(fechaIso: string): string {
  return `gym_respaldo_${fechaIso}.db`;
}

type Copia = InstanceType<Sqlite3Static["oo1"]["DB"]>;

/** Abre una copia de los bytes en la memoria de SQLite (no toca la base real) y le aplica `usar`.
 * Devuelve null si no es un respaldo de esta app: sin la firma, dañado o con otras tablas. */
function conCopia<T>(sqlite3: Sqlite3Static, datos: Uint8Array, usar: (copia: Copia) => T): T | null {
  if (String.fromCharCode(...datos.slice(0, 16)) !== FIRMA) return null;
  const ruta = "/revisar_respaldo.db";
  sqlite3.capi.sqlite3_js_posix_create_file(ruta, datos);
  let copia: Copia | null = null;
  try {
    copia = new sqlite3.oo1.DB(ruta, "r");
    const tablas = new Set(copia.selectArrays("SELECT name FROM sqlite_master WHERE type = 'table'").flat());
    return TABLAS_REQUERIDAS.every((t) => tablas.has(t)) ? usar(copia) : null;
  } catch {
    return null; // archivo dañado: tiene la firma pero no se puede leer
  } finally {
    copia?.close();
  }
}

/** true si los bytes son una base SQLite con las tablas de esta app (de la v1 o la v2). */
export function esRespaldoValido(sqlite3: Sqlite3Static, datos: Uint8Array): boolean {
  return conCopia(sqlite3, datos, () => true) ?? false;
}

export type ResumenRespaldo = { series: number; ultimaFecha: string | null };

/** Cuántas series trae un respaldo y la fecha de la última sesión con series. null si no es válido. */
export function resumirRespaldo(sqlite3: Sqlite3Static, datos: Uint8Array): ResumenRespaldo | null {
  return conCopia(sqlite3, datos, (copia) => {
    const [series, ultimaFecha] = copia.selectArray(
      "SELECT COUNT(*), MAX(se.fecha) FROM series s JOIN sesiones se ON se.id = s.sesion_id",
    ) as [number, string | null];
    return { series: Number(series), ultimaFecha };
  });
}
