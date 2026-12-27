// Mismos casos que v1/tests/test_db.py (salvo carpeta_de_datos/rutas_de_bases: en la v2 no hay carpetas).
import { afterEach, beforeEach, describe, expect, test } from "vitest";
import { serie, sugerirProximaSesion } from "../logica/progresion";
import * as bd from "./bd";
import { baseNueva, baseVacia } from "./enMemoria";

let con: bd.BD;
let modoId: number;
let banca: number;

const MODO = {
  nombre: "hipertrofia",
  repMin: 6,
  repMax: 12,
  rirMin: 1,
  rirMax: 3,
  descansoCompuesto: "2 a 3 min",
  descansoAislado: "1 a 2 min",
  fuente: "Pendiente de verificar",
};
const curl = (extra: Partial<bd.DatosEjercicio> = {}) =>
  bd.guardarEjercicio(con, {
    nombre: "Curl",
    modoId,
    repMin: 8,
    repMax: 12,
    incrementoKg: 2.268,
    unidadIngreso: "lb",
    mancuernas: 2,
    tipo: "aislado",
    ...extra,
  });

beforeEach(() => {
  con = baseNueva(); // base nueva en memoria para cada prueba
  modoId = bd.guardarModo(con, MODO);
  banca = bd.guardarEjercicio(con, {
    nombre: "Press banca",
    modoId,
    repMin: 8,
    repMax: 12,
    incrementoKg: 5,
    unidadIngreso: "kg",
    mancuernas: 0,
    tipo: "compuesto",
  });
});
afterEach(() => con.close());

describe("crear y guardar", () => {
  test("crear las tablas dos veces no falla", () => bd.crearTablas(con));
  test("guardar el mismo modo dos veces devuelve el mismo id", () => expect(bd.guardarModo(con, MODO)).toBe(modoId));
  test("rango fuera del modo da error", () => expect(() => curl({ repMin: 10, repMax: 15 })).toThrow(/rango/));
  test("la base rechaza una unidad inválida", () =>
    expect(() => curl({ unidadIngreso: "libras" })).toThrow(/CONSTRAINT/));
  test("serie de una sesión inexistente da error", () => {
    expect(() => bd.registrarSerie(con, 999, banca, 60, 10, 2)).toThrow(/FOREIGN KEY/);
  });
  test("el orden de las series se calcula solo", () => {
    const sesion = bd.crearSesion(con, "2026-12-26");
    for (let i = 0; i < 3; i++) bd.registrarSerie(con, sesion, banca, 60, 10, 2);
    expect(con.selectArrays("SELECT orden FROM series ORDER BY id").flat()).toEqual([1, 2, 3]);
  });
  test("la base rechaza un grupo inválido", () => expect(() => curl({ grupo: "brazos" })).toThrow(/CONSTRAINT/));
});

describe("historial", () => {
  test("vacío", () => expect(bd.historialDeEjercicio(con, banca)).toEqual([]));
  test("agrupa por sesión y ordena por fecha", () => {
    // Se registra primero la sesión más nueva, para comprobar que ordena por fecha.
    const nueva = bd.crearSesion(con, "2026-12-29");
    bd.registrarSerie(con, nueva, banca, 62.5, 8, 2);
    const vieja = bd.crearSesion(con, "2026-12-26");
    bd.registrarSerie(con, vieja, banca, 60, 12, 2);
    bd.registrarSerie(con, vieja, banca, 60, 11, 1);
    expect(bd.historialDeEjercicio(con, banca)).toEqual([[serie(60, 12, 2), serie(60, 11, 1)], [serie(62.5, 8, 2)]]);
  });
  test("solo trae el ejercicio pedido", () => {
    const c = curl();
    const sesion = bd.crearSesion(con, "2026-12-26");
    bd.registrarSerie(con, sesion, banca, 60, 10, 2);
    bd.registrarSerie(con, sesion, c, 11.34, 12, 2);
    expect(bd.historialDeEjercicio(con, c)).toEqual([[serie(11.34, 12, 2)]]);
  });
});

describe("configuración y sugerencia", () => {
  test("config del ejercicio", () => {
    expect(bd.configDeEjercicio(con, banca)).toEqual({
      repMin: 8,
      repMax: 12,
      incrementoKg: 5,
      rirMin: 1,
      unidad: "kg",
    });
  });
  test("de la base a la sugerencia (integración)", () => {
    const sesion = bd.crearSesion(con, "2026-12-26");
    for (let i = 0; i < 3; i++) bd.registrarSerie(con, sesion, banca, 60, 12, 2);
    const sugerencia = sugerirProximaSesion(bd.historialDeEjercicio(con, banca), bd.configDeEjercicio(con, banca));
    expect(sugerencia.accion).toBe("subir");
    expect(sugerencia.pesoKg).toBe(65);
  });
  test("la config trae la unidad", () => expect(bd.configDeEjercicio(con, curl()).unidad).toBe("lb"));
  test("parámetros del modo según el tipo", () => {
    const c = curl();
    expect(bd.parametrosDelModo(con, banca).descanso).toBe("2 a 3 min");
    expect(bd.parametrosDelModo(con, c).descanso).toBe("1 a 2 min");
    expect(bd.parametrosDelModo(con, c).fuente).toBe("Pendiente de verificar");
  });
});

describe("funciones para la pantalla", () => {
  test("sesionDeFecha crea una sola vez", () => {
    expect(bd.sesionDeFecha(con, "2026-12-26")).toBe(bd.sesionDeFecha(con, "2026-12-26"));
    expect(bd.buscarSesion(con, "2026-12-27")).toBeNull();
  });
  test("series de la sesión y borrar la última", () => {
    const sesion = bd.sesionDeFecha(con, "2026-12-26");
    bd.registrarSerie(con, sesion, banca, 60, 10, 2);
    bd.registrarSerie(con, sesion, banca, 60, 9, 1);
    const series = bd.seriesDeSesion(con, sesion, banca);
    expect(series.map((s) => s.serie)).toEqual([serie(60, 10, 2), serie(60, 9, 1)]);
    bd.borrarSerie(con, series[1]?.id ?? -1);
    expect(bd.seriesDeSesion(con, sesion, banca).map((s) => s.serie)).toEqual([serie(60, 10, 2)]);
  });
  test("última serie", () => {
    expect(bd.ultimaSerie(con, banca)).toBeNull();
    const sesion = bd.sesionDeFecha(con, "2026-12-26");
    bd.registrarSerie(con, sesion, banca, 60, 10, 2);
    bd.registrarSerie(con, sesion, banca, 60, 8, 1);
    expect(bd.ultimaSerie(con, banca)).toEqual(serie(60, 8, 1));
  });
  test("listar ejercicios", () => {
    const [ejercicio, ...resto] = bd.listarEjercicios(con);
    expect(resto).toEqual([]);
    expect(ejercicio?.nombre).toBe("Press banca");
    expect(ejercicio?.unidadIngreso).toBe("kg");
    expect(ejercicio?.sumaPesoCorporal).toBe(false);
  });
});

describe("sugerencia, última vez y progreso", () => {
  beforeEach(() => {
    const vieja = bd.crearSesion(con, "2026-12-22");
    bd.registrarSerie(con, vieja, banca, 60, 12, 2);
    bd.registrarSerie(con, vieja, banca, 60, 11, 2);
    const hoy = bd.crearSesion(con, "2026-12-26");
    bd.registrarSerie(con, hoy, banca, 65, 8, 2);
  });
  test("historial antes de una fecha excluye esa fecha", () => {
    expect(bd.historialDeEjercicio(con, banca, "2026-12-26")).toEqual([[serie(60, 12, 2), serie(60, 11, 2)]]);
    expect(bd.historialDeEjercicio(con, banca)).toHaveLength(2);
  });
  test("última sesión con fecha", () => {
    expect(bd.ultimaSesion(con, banca)).toEqual(["2026-12-26", [serie(65, 8, 2)]]);
    expect(bd.ultimaSesion(con, banca, "2026-12-26")?.[0]).toBe("2026-12-22");
  });
  test("progreso: una fila por sesión", () => {
    expect(bd.progresoDeEjercicio(con, banca)).toEqual([
      { fecha: "2026-12-22", pesoKg: 60, repsTotal: 23, repsMax: 12 },
      { fecha: "2026-12-26", pesoKg: 65, repsTotal: 8, repsMax: 8 },
    ]);
  });
});

test("última sesión vacía", () => expect(bd.ultimaSesion(con, banca)).toBeNull());

describe("peso corporal", () => {
  test("uno por día y ordenado", () => {
    bd.guardarPesoCorporal(con, "2026-12-20", 64.0);
    bd.guardarPesoCorporal(con, "2026-12-01", 63.8);
    bd.guardarPesoCorporal(con, "2026-12-20", 64.2); // mismo día: reemplaza
    expect(bd.historialPesoCorporal(con)).toEqual([
      ["2026-12-01", 63.8],
      ["2026-12-20", 64.2],
    ]);
    bd.borrarPesoCorporal(con, "2026-12-01");
    expect(bd.historialPesoCorporal(con)).toEqual([["2026-12-20", 64.2]]);
  });
  test("la base rechaza un peso inválido", () => {
    expect(() => bd.guardarPesoCorporal(con, "2026-12-20", 0)).toThrow(/CONSTRAINT/);
  });
});

test("horas del día, de todos los ejercicios", () => {
  const sesion = bd.sesionDeFecha(con, "2026-12-26");
  bd.registrarSerie(con, sesion, banca, 60, 10, 2, "18:40");
  bd.registrarSerie(con, sesion, banca, 60, 9, 2, "18:05");
  bd.registrarSerie(con, sesion, banca, 60, 8, 2); // importada: sin hora
  expect(bd.horasDeFecha(con, "2026-12-26")).toEqual(["18:05", "18:40"]);
});

describe("ajustes: salto propio y preferencias", () => {
  test("el salto propio tiene prioridad", () => {
    bd.cambiarIncremento(con, banca, 2.5);
    expect(bd.configDeEjercicio(con, banca).incrementoKg).toBe(2.5);
    const e = bd.listarEjercicios(con).find((x) => x.id === banca);
    expect([e?.incrementoKg, e?.incrementoPropio, e?.incrementoConfig]).toEqual([2.5, 2.5, 5]);
    bd.cambiarIncremento(con, banca, null); // volver al de configuración
    expect(bd.configDeEjercicio(con, banca).incrementoKg).toBe(5);
  });
  test("salto propio inválido", () => expect(() => bd.cambiarIncremento(con, banca, 0)).toThrow(/CONSTRAINT/));
  test("los ajustes se guardan", () => {
    expect(bd.leerAjuste(con, "vista_unidad", "Según el ejercicio")).toBe("Según el ejercicio");
    bd.guardarAjuste(con, "vista_unidad", "lb");
    bd.guardarAjuste(con, "vista_unidad", "kg");
    expect(bd.leerAjuste(con, "vista_unidad", "x")).toBe("kg");
  });
});

describe("modo por ejercicio y provisionales", () => {
  test("cambiar a fuerza usa su rango; volver lo recupera", () => {
    bd.guardarModo(con, { ...MODO, nombre: "fuerza", repMin: 3, repMax: 6 });
    bd.cambiarModo(con, banca, "fuerza");
    expect(bd.configDeEjercicio(con, banca)).toMatchObject({ repMin: 3, repMax: 6 });
    expect(bd.listarModos(con)).toEqual(["hipertrofia", "fuerza"]);
    bd.cambiarModo(con, banca, "hipertrofia"); // el mismo de configuración = volver al original
    expect(bd.listarEjercicios(con)[0]?.modoPropioId).toBeNull();
    expect(bd.configDeEjercicio(con, banca)).toMatchObject({ repMin: 8, repMax: 12 });
  });
  test("modo inexistente da error", () => expect(() => bd.cambiarModo(con, banca, "cardio")).toThrow(/No existe/));
  test("solo se borran los provisionales, con sus series", () => {
    expect(() => bd.borrarEjercicioProvisional(con, banca)).toThrow(/provisionales/);
    const p = curl({ provisional: true });
    bd.registrarSerie(con, bd.sesionDeFecha(con, "2026-12-26"), p, 10, 10, 2);
    bd.borrarEjercicioProvisional(con, p);
    expect(bd.idDeEjercicio(con, "Curl")).toBeNull();
    expect(con.selectValue("SELECT COUNT(*) FROM series")).toBe(0);
  });
});

// ---------- Migración: un respaldo de una versión antigua de la v1 ----------

const ESQUEMA_ANTIGUO = `
CREATE TABLE modos (id INTEGER PRIMARY KEY, nombre TEXT NOT NULL UNIQUE, rep_min INTEGER NOT NULL,
    rep_max INTEGER NOT NULL, rir_min INTEGER NOT NULL, rir_max INTEGER NOT NULL,
    descanso_compuesto TEXT NOT NULL, descanso_aislado TEXT NOT NULL, fuente TEXT NOT NULL);
CREATE TABLE ejercicios (id INTEGER PRIMARY KEY, nombre TEXT NOT NULL UNIQUE,
    modo_id INTEGER NOT NULL REFERENCES modos(id), rep_min INTEGER NOT NULL, rep_max INTEGER NOT NULL,
    incremento_kg REAL NOT NULL, unidad_ingreso TEXT NOT NULL, mancuernas INTEGER NOT NULL,
    tipo TEXT NOT NULL);
CREATE TABLE sesiones (id INTEGER PRIMARY KEY, fecha TEXT NOT NULL);
CREATE TABLE series (id INTEGER PRIMARY KEY, sesion_id INTEGER NOT NULL REFERENCES sesiones(id),
    ejercicio_id INTEGER NOT NULL REFERENCES ejercicios(id), orden INTEGER NOT NULL,
    peso_kg REAL NOT NULL, repeticiones INTEGER NOT NULL, rir INTEGER NOT NULL);
INSERT INTO modos VALUES (1, 'hipertrofia', 6, 12, 1, 3, '2 a 3 min', '1 a 2 min', 'x');
INSERT INTO ejercicios VALUES (1, 'Press de banca', 1, 6, 10, 5.0, 'kg', 0, 'compuesto');
INSERT INTO sesiones VALUES (1, '2026-12-22');
INSERT INTO series VALUES (1, 1, 1, 1, 60, 10, 2);
`;

describe("migración de una base antigua", () => {
  let vieja: bd.BD;
  beforeEach(() => {
    vieja = baseVacia();
    vieja.exec(ESQUEMA_ANTIGUO);
    bd.crearTablas(vieja); // aquí corre la migración
  });
  afterEach(() => vieja.close());

  const columnas = (tabla: string) => vieja.selectArrays(`PRAGMA table_info(${tabla})`).map((f) => f[1]);

  test("agrega todas las columnas nuevas sin perder datos", () => {
    for (const [tabla, nuevas] of Object.entries(bd.COLUMNAS_NUEVAS)) {
      expect(columnas(tabla)).toEqual(expect.arrayContaining(nuevas.map(([c]) => c)));
    }
    expect(bd.historialDeEjercicio(vieja, 1)).toEqual([[serie(60, 10, 2)]]); // el historial sigue ahí
    bd.crearTablas(vieja); // correrla otra vez no falla
  });
  test("valores por defecto y tabla nueva", () => {
    const [e] = bd.listarEjercicios(vieja);
    expect(e).toMatchObject({ sumaPesoCorporal: false, video: null, provisional: false, modoPropioId: null });
    expect(e?.modo).toBe("hipertrofia"); // sigue en su modo de siempre
    expect(bd.historialPesoCorporal(vieja)).toEqual([]); // tabla nueva creada
    expect(bd.parametrosDelModo(vieja, 1).descansoSeg).toBeNull(); // hasta que se recargue el modo
  });
});
