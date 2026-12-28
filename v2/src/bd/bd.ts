// Base de datos SQLite: tablas, guardar y leer. Traducción de v1/db.py, con el MISMO esquema:
// un respaldo .db de la v1 se abre en la v2 y al revés.
//
// Las funciones son sincrónicas y reciben la base abierta (bd), igual que en la v1 recibían la conexión.
// En el navegador corren dentro del worker (trabajador.ts); en las pruebas, directo en Node con una base en memoria.
import type { Database } from "@sqlite.org/sqlite-wasm";
import type { Grupo, TipoEjercicio } from "../logica/equipo";
import type { ConfigEjercicio, Serie, Sesion } from "../logica/progresion";
import { clave } from "../logica/textos";
import type { Unidad } from "../logica/unidades";

export type BD = Database;

export const ESQUEMA = `
CREATE TABLE IF NOT EXISTS modos (
    id                 INTEGER PRIMARY KEY,
    nombre             TEXT NOT NULL UNIQUE,
    rep_min            INTEGER NOT NULL,
    rep_max            INTEGER NOT NULL,
    rir_min            INTEGER NOT NULL,
    rir_max            INTEGER NOT NULL,
    descanso_compuesto TEXT NOT NULL,
    descanso_aislado   TEXT NOT NULL,
    fuente             TEXT NOT NULL,
    descanso_compuesto_seg INTEGER,  -- con cuánto parte el temporizador de descanso
    descanso_aislado_seg   INTEGER
);

CREATE TABLE IF NOT EXISTS ejercicios (
    id             INTEGER PRIMARY KEY,
    nombre         TEXT NOT NULL UNIQUE,
    modo_id        INTEGER NOT NULL REFERENCES modos(id),
    rep_min        INTEGER NOT NULL,
    rep_max        INTEGER NOT NULL,
    incremento_kg  REAL NOT NULL CHECK (incremento_kg > 0),
    unidad_ingreso TEXT NOT NULL CHECK (unidad_ingreso IN ('kg', 'lb')),
    mancuernas     INTEGER NOT NULL CHECK (mancuernas IN (0, 1, 2)),
    tipo           TEXT NOT NULL CHECK (tipo IN ('compuesto', 'aislado')),
    grupo          TEXT CHECK (grupo IN ('push', 'pull', 'legs', 'core')),
    suma_peso_corporal INTEGER NOT NULL DEFAULT 0 CHECK (suma_peso_corporal IN (0, 1)),
    video          TEXT,
    provisional    INTEGER NOT NULL DEFAULT 0 CHECK (provisional IN (0, 1)),  -- agregado desde la app
    incremento_propio REAL CHECK (incremento_propio IS NULL OR incremento_propio > 0),  -- ajustado en la app
    modo_propio_id INTEGER REFERENCES modos(id),  -- elegido en la app (ej. fuerza); manda sobre modo_id
    de_base        INTEGER NOT NULL DEFAULT 0 CHECK (de_base IN (0, 1))  -- vino de la base grande (Fase 3)
);

CREATE TABLE IF NOT EXISTS ajustes (  -- preferencias de la app (ej. unidad para mostrar)
    clave TEXT PRIMARY KEY,
    valor TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS peso_corporal (
    id      INTEGER PRIMARY KEY,
    fecha   TEXT NOT NULL UNIQUE,  -- un registro por día
    peso_kg REAL NOT NULL CHECK (peso_kg > 0)
);

CREATE TABLE IF NOT EXISTS sesiones (
    id    INTEGER PRIMARY KEY,
    fecha TEXT NOT NULL  -- formato 'AAAA-MM-DD'
);

CREATE TABLE IF NOT EXISTS series (
    id           INTEGER PRIMARY KEY,
    sesion_id    INTEGER NOT NULL REFERENCES sesiones(id),
    ejercicio_id INTEGER NOT NULL REFERENCES ejercicios(id),
    orden        INTEGER NOT NULL,
    peso_kg      REAL NOT NULL CHECK (peso_kg >= 0),
    repeticiones INTEGER NOT NULL CHECK (repeticiones > 0),
    rir          INTEGER NOT NULL CHECK (rir >= 0),
    hora         TEXT  -- 'HH:MM' local al guardarla en la app; NULL si se importó o es de otro día
);
`;

/** Activa las llaves foráneas (SQLite las trae apagadas). Se llama una vez al abrir la base. */
export function prepararConexion(bd: BD): void {
  bd.exec("PRAGMA foreign_keys = ON");
}

/** Columnas agregadas después de crear cada tabla, en orden (igual que COLUMNAS_NUEVAS de la v1). */
export const COLUMNAS_NUEVAS: Record<string, [columna: string, definicion: string][]> = {
  ejercicios: [
    ["grupo", "TEXT CHECK (grupo IN ('push', 'pull', 'legs', 'core'))"],
    ["suma_peso_corporal", "INTEGER NOT NULL DEFAULT 0 CHECK (suma_peso_corporal IN (0, 1))"],
    ["video", "TEXT"],
    ["provisional", "INTEGER NOT NULL DEFAULT 0 CHECK (provisional IN (0, 1))"],
    ["incremento_propio", "REAL CHECK (incremento_propio IS NULL OR incremento_propio > 0)"],
    ["modo_propio_id", "INTEGER REFERENCES modos(id)"],
    ["de_base", "INTEGER NOT NULL DEFAULT 0 CHECK (de_base IN (0, 1))"],
  ],
  modos: [
    ["descanso_compuesto_seg", "INTEGER"],
    ["descanso_aislado_seg", "INTEGER"],
  ],
  series: [["hora", "TEXT"]],
};

/**
 * Pone al día las bases creadas con una versión anterior del esquema (ej. un respaldo viejo de la v1).
 * CREATE TABLE IF NOT EXISTS no modifica una tabla que ya existe: las columnas nuevas se agregan aparte.
 */
export function migrar(bd: BD): void {
  for (const [tabla, nuevas] of Object.entries(COLUMNAS_NUEVAS)) {
    const columnas = new Set(bd.selectArrays(`PRAGMA table_info(${tabla})`).map((fila) => fila[1]));
    for (const [columna, definicion] of nuevas) {
      if (!columnas.has(columna)) bd.exec(`ALTER TABLE ${tabla} ADD COLUMN ${columna} ${definicion}`);
    }
  }
}

export function crearTablas(bd: BD): void {
  bd.transaction(() => {
    bd.exec(ESQUEMA);
    migrar(bd);
  });
}

// ---------- Ayudantes ----------

/** El primer valor de la primera fila, o null si no hay filas. */
function valor(bd: BD, sql: string, parametros: (string | number | null)[] = []): string | number | null {
  const v = bd.selectValue(sql, parametros);
  return v === undefined ? null : (v as string | number | null);
}

function numero(bd: BD, sql: string, parametros: (string | number | null)[] = []): number | null {
  const v = valor(bd, sql, parametros);
  return v === null ? null : Number(v);
}

// ---------- Guardar ----------

export type DatosModo = {
  nombre: string;
  repMin: number;
  repMax: number;
  rirMin: number;
  rirMax: number;
  descansoCompuesto: string;
  descansoAislado: string;
  fuente: string;
  descansoCompuestoSeg?: number | null;
  descansoAisladoSeg?: number | null;
};

/** Crea el modo, o lo actualiza si ya existe uno con ese nombre. Devuelve su id. */
export function guardarModo(bd: BD, m: DatosModo): number {
  return Number(
    bd.selectValue(
      `INSERT INTO modos (nombre, rep_min, rep_max, rir_min, rir_max, descanso_compuesto, descanso_aislado, fuente,
                          descanso_compuesto_seg, descanso_aislado_seg)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
       ON CONFLICT (nombre) DO UPDATE SET
           rep_min = excluded.rep_min, rep_max = excluded.rep_max,
           rir_min = excluded.rir_min, rir_max = excluded.rir_max,
           descanso_compuesto = excluded.descanso_compuesto, descanso_aislado = excluded.descanso_aislado,
           fuente = excluded.fuente,
           descanso_compuesto_seg = excluded.descanso_compuesto_seg,
           descanso_aislado_seg = excluded.descanso_aislado_seg
       RETURNING id`,
      [
        m.nombre,
        m.repMin,
        m.repMax,
        m.rirMin,
        m.rirMax,
        m.descansoCompuesto,
        m.descansoAislado,
        m.fuente,
        m.descansoCompuestoSeg ?? null,
        m.descansoAisladoSeg ?? null,
      ],
    ),
  );
}

export type DatosEjercicio = {
  nombre: string;
  modoId: number;
  repMin: number;
  repMax: number;
  incrementoKg: number;
  unidadIngreso: Unidad | string; // string: la base es la que rechaza una unidad inválida (como en la v1)
  mancuernas: number;
  tipo: TipoEjercicio;
  grupo?: Grupo | string | null;
  sumaPesoCorporal?: boolean;
  video?: string | null;
  provisional?: boolean;
  deBase?: boolean;
};

/**
 * Crea el ejercicio, o lo actualiza si ya existe uno con ese nombre. Devuelve su id.
 * Su rango debe quedar dentro del rango del modo.
 */
export function guardarEjercicio(bd: BD, e: DatosEjercicio): number {
  const rango = bd.selectArrays("SELECT rep_min, rep_max FROM modos WHERE id = ?", [e.modoId])[0];
  if (rango === undefined) throw new Error(`No existe el modo con id ${e.modoId}.`);
  const [modoMin, modoMax] = rango.map(Number) as [number, number];
  if (!(modoMin <= e.repMin && e.repMin <= e.repMax && e.repMax <= modoMax)) {
    throw new Error(`El rango ${e.repMin}–${e.repMax} debe estar dentro del rango del modo (${modoMin}–${modoMax}).`);
  }
  // unidad_ingreso NO se actualiza: la de configuración es solo la inicial; después manda la que elijas en la app.
  // provisional: al pasar un ejercicio de la app a la configuración queda en 0 (aceptado).
  return Number(
    bd.selectValue(
      `INSERT INTO ejercicios (nombre, modo_id, rep_min, rep_max, incremento_kg, unidad_ingreso, mancuernas, tipo,
                               grupo, suma_peso_corporal, video, provisional, de_base)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
       ON CONFLICT (nombre) DO UPDATE SET
           modo_id = excluded.modo_id, rep_min = excluded.rep_min, rep_max = excluded.rep_max,
           incremento_kg = excluded.incremento_kg, mancuernas = excluded.mancuernas, tipo = excluded.tipo,
           grupo = excluded.grupo, suma_peso_corporal = excluded.suma_peso_corporal, video = excluded.video,
           provisional = excluded.provisional, de_base = excluded.de_base
       RETURNING id`,
      [
        e.nombre,
        e.modoId,
        e.repMin,
        e.repMax,
        e.incrementoKg,
        e.unidadIngreso,
        e.mancuernas,
        e.tipo,
        e.grupo ?? null,
        e.sumaPesoCorporal ? 1 : 0,
        e.video ?? null,
        e.provisional ? 1 : 0,
        e.deBase ? 1 : 0,
      ],
    ),
  );
}

export function crearSesion(bd: BD, fecha: string): number {
  return Number(bd.selectValue("INSERT INTO sesiones (fecha) VALUES (?) RETURNING id", [fecha]));
}

/** La sesión de ese día; si no existe, la crea. */
export function sesionDeFecha(bd: BD, fecha: string): number {
  return buscarSesion(bd, fecha) ?? crearSesion(bd, fecha);
}

export function cambiarUnidad(bd: BD, ejercicioId: number, unidad: Unidad): void {
  bd.exec("UPDATE ejercicios SET unidad_ingreso = ? WHERE id = ?", { bind: [unidad, ejercicioId] });
}

export function borrarSerie(bd: BD, serieId: number): void {
  bd.exec("DELETE FROM series WHERE id = ?", { bind: [serieId] });
}

/**
 * Guarda una serie. El orden (1, 2, 3...) se calcula solo dentro de la sesión y el ejercicio.
 * hora: "HH:MM" local, para saber cuándo empezó y terminó la sesión.
 */
export function registrarSerie(
  bd: BD,
  sesionId: number,
  ejercicioId: number,
  pesoKg: number,
  repeticiones: number,
  rir: number,
  hora: string | null = null,
): number {
  const cantidad = numero(bd, "SELECT COUNT(*) FROM series WHERE sesion_id = ? AND ejercicio_id = ?", [
    sesionId,
    ejercicioId,
  ]);
  return Number(
    bd.selectValue(
      `INSERT INTO series (sesion_id, ejercicio_id, orden, peso_kg, repeticiones, rir, hora)
       VALUES (?, ?, ?, ?, ?, ?, ?) RETURNING id`,
      [sesionId, ejercicioId, (cantidad ?? 0) + 1, pesoKg, repeticiones, rir, hora],
    ),
  );
}

// ---------- Leer ----------

export function idDeEjercicio(bd: BD, nombre: string): number | null {
  return numero(bd, "SELECT id FROM ejercicios WHERE nombre = ?", [nombre]);
}

export function buscarSesion(bd: BD, fecha: string): number | null {
  return numero(bd, "SELECT id FROM sesiones WHERE fecha = ? ORDER BY id LIMIT 1", [fecha]);
}

// El modo que manda: el elegido en la app (modo_propio_id) o, si no hay, el de configuración.
// Con un modo elegido en la app, el rango de reps es el de ESE modo (el del ejercicio es de hipertrofia).
const MODO_EFECTIVO = "JOIN modos AS m ON m.id = COALESCE(e.modo_propio_id, e.modo_id)";
const REP_MIN = "CASE WHEN e.modo_propio_id IS NULL THEN e.rep_min ELSE m.rep_min END";
const REP_MAX = "CASE WHEN e.modo_propio_id IS NULL THEN e.rep_max ELSE m.rep_max END";

export type EjercicioGuardado = {
  id: number;
  nombre: string;
  repMin: number; // los del modo que manda
  repMax: number;
  repMinConfig: number; // el rango original del ejercicio, aunque ahora use otro modo
  repMaxConfig: number;
  incrementoKg: number; // el que se usa (propio o de configuración)
  unidadIngreso: Unidad;
  tipo: TipoEjercicio;
  grupo: Grupo | null;
  mancuernas: number;
  sumaPesoCorporal: boolean;
  video: string | null;
  provisional: boolean;
  incrementoPropio: number | null;
  incrementoConfig: number;
  modo: string;
  modoPropioId: number | null;
  deBase: boolean;
};

export function listarEjercicios(bd: BD): EjercicioGuardado[] {
  const filas = bd.selectObjects(
    `SELECT e.id, e.nombre, ${REP_MIN} AS repMin, ${REP_MAX} AS repMax,
            e.rep_min AS repMinConfig, e.rep_max AS repMaxConfig,
            COALESCE(e.incremento_propio, e.incremento_kg) AS incrementoKg, e.unidad_ingreso AS unidadIngreso,
            e.tipo, e.grupo, e.mancuernas, e.suma_peso_corporal AS sumaPesoCorporal, e.video, e.provisional,
            e.incremento_propio AS incrementoPropio, e.incremento_kg AS incrementoConfig, m.nombre AS modo,
            e.modo_propio_id AS modoPropioId, e.de_base AS deBase
     FROM ejercicios AS e ${MODO_EFECTIVO} ORDER BY e.id`,
  );
  return filas.map((f) => ({
    ...(f as unknown as EjercicioGuardado),
    sumaPesoCorporal: f.sumaPesoCorporal === 1,
    provisional: f.provisional === 1,
    deBase: f.deBase === 1,
  }));
}

const aSerie = (fila: (string | number | null)[]): Serie => ({
  pesoKg: Number(fila[0]),
  repeticiones: Number(fila[1]),
  rir: Number(fila[2]),
});

/** Series de un ejercicio en una sesión, en orden. Cada una con su id (para poder borrarla). */
export function seriesDeSesion(bd: BD, sesionId: number, ejercicioId: number): { id: number; serie: Serie }[] {
  return bd
    .selectArrays(
      "SELECT id, peso_kg, repeticiones, rir FROM series WHERE sesion_id = ? AND ejercicio_id = ? ORDER BY orden",
      [sesionId, ejercicioId],
    )
    .map((fila) => ({ id: Number(fila[0]), serie: aSerie(fila.slice(1) as (string | number | null)[]) }));
}

/** La serie más reciente del ejercicio (para prellenar el formulario). */
export function ultimaSerie(bd: BD, ejercicioId: number): Serie | null {
  return historialDeEjercicio(bd, ejercicioId).at(-1)?.at(-1) ?? null;
}

/** La configuración que necesita la regla de progresión. */
export function configDeEjercicio(bd: BD, ejercicioId: number): ConfigEjercicio {
  const fila = bd.selectArrays(
    `SELECT ${REP_MIN}, ${REP_MAX}, COALESCE(e.incremento_propio, e.incremento_kg), m.rir_min, e.unidad_ingreso
     FROM ejercicios AS e ${MODO_EFECTIVO} WHERE e.id = ?`,
    [ejercicioId],
  )[0];
  if (fila === undefined) throw new Error(`No existe el ejercicio con id ${ejercicioId}.`);
  return {
    repMin: Number(fila[0]),
    repMax: Number(fila[1]),
    incrementoKg: Number(fila[2]),
    rirMin: Number(fila[3]),
    unidad: fila[4] as Unidad,
  };
}

export type ParametrosModo = {
  modo: string;
  tipo: TipoEjercicio;
  fuente: string;
  descanso: string;
  descansoSeg: number | null; // null si el modo no lo trae (base vieja sin recargar)
};

/** Descanso sugerido (según compuesto/aislado) y fuente del modo que manda en el ejercicio. */
export function parametrosDelModo(bd: BD, ejercicioId: number): ParametrosModo {
  const f = bd.selectObjects(
    `SELECT m.nombre AS modo, e.tipo, m.descanso_compuesto AS dc, m.descanso_aislado AS da, m.fuente,
            m.descanso_compuesto_seg AS sc, m.descanso_aislado_seg AS sa
     FROM ejercicios AS e ${MODO_EFECTIVO} WHERE e.id = ?`,
    [ejercicioId],
  )[0];
  if (f === undefined) throw new Error(`No existe el ejercicio con id ${ejercicioId}.`);
  const compuesto = f.tipo === "compuesto";
  const seg = compuesto ? f.sc : f.sa;
  return {
    modo: String(f.modo),
    tipo: f.tipo as TipoEjercicio,
    fuente: String(f.fuente),
    descanso: String(compuesto ? f.dc : f.da),
    descansoSeg: seg === null || seg === undefined ? null : Number(seg),
  };
}

/** Base común: [[fecha, series], ...] de la más antigua a la más reciente. antesDe deja fuera esa fecha y las posteriores. */
function sesionesConFecha(bd: BD, ejercicioId: number, antesDe: string | null): [string, Sesion][] {
  let consulta = `SELECT s.sesion_id, se.fecha, s.peso_kg, s.repeticiones, s.rir
                  FROM series AS s JOIN sesiones AS se ON se.id = s.sesion_id
                  WHERE s.ejercicio_id = ?`;
  const parametros: (string | number)[] = [ejercicioId];
  if (antesDe !== null) {
    consulta += " AND se.fecha < ?";
    parametros.push(antesDe);
  }
  consulta += " ORDER BY se.fecha, se.id, s.orden";

  const resultado: [string, Sesion][] = [];
  let sesionActual: unknown = null;
  for (const fila of bd.selectArrays(consulta, parametros)) {
    if (fila[0] !== sesionActual) {
      resultado.push([String(fila[1]), []]); // empieza una sesión nueva
      sesionActual = fila[0];
    }
    resultado.at(-1)?.[1].push(aSerie(fila.slice(2) as (string | number | null)[]));
  }
  return resultado;
}

/**
 * Sesiones de un ejercicio, de la más antigua a la más reciente: el formato que recibe sugerirProximaSesion.
 * Con antesDe, solo las anteriores a esa fecha (para sugerir lo de hoy sin contar lo que ya hiciste hoy).
 */
export function historialDeEjercicio(bd: BD, ejercicioId: number, antesDe: string | null = null): Sesion[] {
  return sesionesConFecha(bd, ejercicioId, antesDe).map(([, series]) => series);
}

/** [fecha, series] de la sesión más reciente del ejercicio, o null si no hay. */
export function ultimaSesion(bd: BD, ejercicioId: number, antesDe: string | null = null): [string, Sesion] | null {
  return sesionesConFecha(bd, ejercicioId, antesDe).at(-1) ?? null;
}

/** [[fecha, series], ...] de todas las sesiones del ejercicio (para métricas como el 1RM). */
export function sesionesDeEjercicio(bd: BD, ejercicioId: number): [string, Sesion][] {
  return sesionesConFecha(bd, ejercicioId, null);
}

// ---------- Peso corporal ----------

/** Un registro por día: si ya había uno ese día, lo reemplaza. */
export function guardarPesoCorporal(bd: BD, fecha: string, pesoKg: number): void {
  bd.exec(
    `INSERT INTO peso_corporal (fecha, peso_kg) VALUES (?, ?)
     ON CONFLICT (fecha) DO UPDATE SET peso_kg = excluded.peso_kg`,
    { bind: [fecha, pesoKg] },
  );
}

export function borrarPesoCorporal(bd: BD, fecha: string): void {
  bd.exec("DELETE FROM peso_corporal WHERE fecha = ?", { bind: [fecha] });
}

/** [[fecha, pesoKg], ...] de la más antigua a la más reciente. */
export function historialPesoCorporal(bd: BD): [string, number][] {
  return bd
    .selectArrays("SELECT fecha, peso_kg FROM peso_corporal ORDER BY fecha")
    .map((f) => [String(f[0]), Number(f[1])]);
}

export type FilaProgreso = { fecha: string; pesoKg: number; repsTotal: number; repsMax: number };

/** Una fila por sesión, para el gráfico: fecha, peso (kg) y repeticiones de la sesión. */
export function progresoDeEjercicio(bd: BD, ejercicioId: number): FilaProgreso[] {
  return sesionesConFecha(bd, ejercicioId, null).map(([fecha, series]) => ({
    fecha,
    pesoKg: Math.max(...series.map((s) => s.pesoKg)),
    repsTotal: series.reduce((total, s) => total + s.repeticiones, 0),
    repsMax: Math.max(...series.map((s) => s.repeticiones)),
  }));
}

// ---------- Modos y ejercicios provisionales ----------

export function idDelModo(bd: BD, nombre: string): number | null {
  return numero(bd, "SELECT id FROM modos WHERE nombre = ?", [nombre]);
}

export function rangoDelModo(bd: BD, modoId: number): [number, number] {
  const fila = bd.selectArrays("SELECT rep_min, rep_max FROM modos WHERE id = ?", [modoId])[0];
  if (fila === undefined) throw new Error(`No existe el modo con id ${modoId}.`);
  return [Number(fila[0]), Number(fila[1])];
}

/** Rechazar una propuesta: borra el ejercicio y sus series. Solo si es provisional. */
export function borrarEjercicioProvisional(bd: BD, ejercicioId: number): void {
  if (numero(bd, "SELECT provisional FROM ejercicios WHERE id = ?", [ejercicioId]) !== 1) {
    throw new Error("Solo se pueden borrar ejercicios provisionales (agregados desde la app).");
  }
  bd.transaction(() => {
    bd.exec("DELETE FROM series WHERE ejercicio_id = ?", { bind: [ejercicioId] });
    bd.exec("DELETE FROM ejercicios WHERE id = ?", { bind: [ejercicioId] });
  });
}

/**
 * Cambia el nombre de los ejercicios guardados (viejo -> nuevo), conservando su id, series y ajustes.
 * Si el nombre nuevo ya existe, no hace nada con ese par (no se juntan dos ejercicios).
 */
export function renombrarEjercicios(bd: BD, renombrados: Record<string, string>): void {
  for (const [viejo, nuevo] of Object.entries(renombrados)) {
    bd.exec(
      "UPDATE ejercicios SET nombre = ? WHERE nombre = ? AND NOT EXISTS (SELECT 1 FROM ejercicios WHERE nombre = ?)",
      { bind: [nuevo, viejo, nuevo] },
    );
  }
}

/**
 * Limpieza de la base: borra los ejercicios que vinieron de la base y ya no están en ella, CON sus series.
 * Decisión del usuario (27-12-2026, opción B): no se conservan. Nunca toca tus 38 ni los provisionales.
 * Sin transacción propia: la abre quien la llama, junto con el resto de la carga. Devuelve los nombres borrados.
 */
export function borrarEjerciciosDeBase(bd: BD, nombresQueQuedan: string[]): string[] {
  const quedan = new Set(nombresQueQuedan.map(clave));
  const salen = bd
    .selectArrays("SELECT id, nombre FROM ejercicios WHERE de_base = 1 AND provisional = 0")
    .map(([id, nombre]) => [Number(id), String(nombre)] as const)
    .filter(([, nombre]) => !quedan.has(clave(nombre)));
  for (const [id] of salen) {
    bd.exec("DELETE FROM series WHERE ejercicio_id = ?", { bind: [id] });
    bd.exec("DELETE FROM ejercicios WHERE id = ?", { bind: [id] });
  }
  return salen.map(([, nombre]) => nombre);
}

// ---------- Hora de la sesión ----------

/** Las horas registradas ese día (todas las series, de todos los ejercicios), ordenadas. */
export function horasDeFecha(bd: BD, fecha: string): string[] {
  return bd
    .selectArrays(
      `SELECT series.hora FROM series JOIN sesiones ON sesiones.id = series.sesion_id
       WHERE sesiones.fecha = ? AND series.hora IS NOT NULL ORDER BY series.hora`,
      [fecha],
    )
    .map((f) => String(f[0]));
}

// ---------- Ajustes de la app ----------

/** Salto propio del ejercicio (en kg). null = volver al de configuración. */
export function cambiarIncremento(bd: BD, ejercicioId: number, incrementoKg: number | null): void {
  bd.exec("UPDATE ejercicios SET incremento_propio = ? WHERE id = ?", { bind: [incrementoKg, ejercicioId] });
}

export function leerAjuste(bd: BD, clave: string, porDefecto: string): string {
  const v = valor(bd, "SELECT valor FROM ajustes WHERE clave = ?", [clave]);
  return v === null ? porDefecto : String(v);
}

export function guardarAjuste(bd: BD, clave: string, valorNuevo: string): void {
  bd.exec("INSERT INTO ajustes (clave, valor) VALUES (?, ?) ON CONFLICT (clave) DO UPDATE SET valor = excluded.valor", {
    bind: [clave, valorNuevo],
  });
}

export function listarModos(bd: BD): string[] {
  return bd.selectArrays("SELECT nombre FROM modos ORDER BY id").map((f) => String(f[0]));
}

/** Elige el modo del ejercicio desde la app. null (o el mismo de configuración) = volver al original. */
export function cambiarModo(bd: BD, ejercicioId: number, nombreModo: string | null): void {
  const modoId = nombreModo ? idDelModo(bd, nombreModo) : null;
  if (nombreModo && modoId === null) throw new Error(`No existe el modo «${nombreModo}».`);
  const original = numero(bd, "SELECT modo_id FROM ejercicios WHERE id = ?", [ejercicioId]);
  bd.exec("UPDATE ejercicios SET modo_propio_id = ? WHERE id = ?", {
    bind: [modoId === original ? null : modoId, ejercicioId],
  });
}
