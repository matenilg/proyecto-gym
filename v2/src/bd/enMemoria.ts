// Base SQLite en memoria (no se guarda en ninguna parte). Para las pruebas: nunca toca datos reales.
import sqlite3InitModule from "@sqlite.org/sqlite-wasm";
import { type BD, crearTablas, prepararConexion } from "./bd";

export const sqlite3 = await sqlite3InitModule(); // se carga una vez (el .wasm) y se reutiliza

/** Base vacía, sin tablas. */
export function baseVacia(): BD {
  const bd = new sqlite3.oo1.DB(":memory:", "c");
  prepararConexion(bd);
  return bd;
}

/** Base con las tablas creadas (como db.conectar(":memory:") + db.crear_tablas en la v1). */
export function baseNueva(): BD {
  const bd = baseVacia();
  crearTablas(bd);
  return bd;
}
