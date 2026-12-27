// Mismos casos que v1/tests/test_importar_notas.py (la parte de leer el texto; guardar va en el paso 4).
import { describe, expect, test } from "vitest";
import { BASE, comoEjercicio, disponibles } from "./baseEjercicios";
import { EJERCICIOS } from "./configuracion";
import { buscarEjercicio, type EjercicioImportable, interpretar, RIR_POR_DEFECTO } from "./importarNotas";
import { serie } from "./progresion";
import { lbAKg } from "./unidades";

const HOY = "2026-12-26";

// Como en la app: tus 38 y, detrás, los de la base que no tienes (igual que cargar_configuracion de la v1).
const deLaBase = disponibles(
  EJERCICIOS.map((e) => e.nombre),
  BASE,
).map(comoEjercicio);
const TODOS: EjercicioImportable[] = [
  ...EJERCICIOS.map((e) => ({ ...e, deBase: false })),
  ...deLaBase.map((e) => ({ ...e, deBase: true })),
].map((e, i) => ({ ...e, id: i + 1 }));

const leer = (texto: string) => interpretar(texto, TODOS, HOY);

describe("leer el texto", () => {
  test("formato básico: sin RIR asume 2", () => {
    const { registros, errores } = leer("22/12\nBanca 60x10, 60x9, 60x8");
    expect(errores).toEqual([]);
    expect(registros).toHaveLength(1);
    const r = registros[0];
    expect(r?.fecha).toBe("2026-12-22");
    expect(r?.nombre).toBe("Press de banca");
    expect(r?.series).toEqual([serie(60, 10, RIR_POR_DEFECTO), serie(60, 9, 2), serie(60, 8, 2)]);
    expect(r?.rirAsumido).toBe(true);
  });
  test("con RIR y decimales con coma", () => {
    const { registros, errores } = leer("22/12\nBanca 62,5x8@1, 62.5 x 7 @0");
    expect(errores).toEqual([]);
    expect(registros[0]?.series).toEqual([serie(62.5, 8, 1), serie(62.5, 7, 0)]);
    expect(registros[0]?.rirAsumido).toBe(false);
  });
  test("series repetidas con x3", () => {
    expect(leer("22/12\nRemo 60x10x3").registros[0]?.series).toEqual(Array(3).fill(serie(60, 10, 2)));
  });
  test("peso en la unidad del ejercicio", () => {
    // Pull over se ingresa en lb: 40 -> 40 lb, guardado en kg.
    expect(leer("22/12\nPullover 40x12").registros[0]?.series[0]?.pesoKg).toBeCloseTo(lbAKg(40));
  });
  test("la unidad explícita manda", () => {
    expect(leer("22/12\nPullover 20kg x12").registros[0]?.series[0]?.pesoKg).toBe(20);
  });
  test("nombres sin tildes ni mayúsculas", () => {
    const texto = "22/12\nBULGARA 25x12\nextension de cuadriceps 100x11\nPull up 5x8\nElevaciones laterales 15x12";
    const { registros, errores } = leer(texto);
    expect(errores).toEqual([]);
    expect(registros.map((r) => r.nombre)).toEqual([
      "Sentadilla búlgara",
      "Extensión de cuádriceps",
      "Pull-up",
      "Elevaciones laterales",
    ]);
  });
  test("varias fechas", () => {
    expect(leer("20/12\nBanca 60x10\n\n22/12\nBanca 60x11").registros.map((r) => r.fecha)).toEqual([
      "2026-12-20",
      "2026-12-22",
    ]);
  });
  test("una fecha futura es del año pasado", () => {
    // Hoy es 26/12/2026: un "30/12" no puede ser de este año.
    expect(leer("30/12\nBanca 60x10").registros[0]?.fecha).toBe("2025-12-30");
  });
  test("fecha con año", () => {
    expect(leer("03/11/2026\nBanca 60x10").registros[0]?.fecha).toBe("2026-11-03");
  });
  test("acepta líneas con fin de línea de Windows", () => {
    expect(leer("22/12\r\nBanca 60x10\r\n").registros[0]?.nombre).toBe("Press de banca");
  });
});

describe("errores", () => {
  test("nombre ambiguo", () => {
    const { errores } = leer("22/12\nPull 60x10");
    expect(errores).toHaveLength(1);
    expect(errores[0]?.mensaje).toContain("varios");
  });
  test("nombres cortos que calzan con varios", () => {
    // "laterales" y "extension" calzan con más de uno.
    const { errores } = leer("22/12\nlaterales 15x12\nextension 100x11");
    expect(errores).toHaveLength(2);
    expect(errores.every((e) => e.mensaje.includes("varios"))).toBe(true);
  });
  test("el nombre exacto gana aunque otro lo contenga", () => {
    const { registros, errores } = leer("22/12\nElevaciones laterales 15x12");
    expect(errores).toEqual([]);
    expect(registros[0]?.nombre).toBe("Elevaciones laterales");
  });
  test("nombre desconocido", () => {
    expect(leer("22/12\nEjercicio inventado 30x10").errores[0]?.mensaje).toContain("No reconozco");
  });
  test("ejercicio sin fecha", () => {
    expect(leer("Banca 60x10").errores[0]?.mensaje).toContain("fecha");
  });
  test("línea sin series", () => {
    expect(leer("22/12\nBanca: me sentí cansado").errores[0]?.numeroLinea).toBe(2);
  });
  test("fecha que no existe (31/02)", () => {
    expect(leer("31/02\nBanca 60x10").errores[0]?.mensaje).toBe("Fecha inválida.");
  });
});

describe("con la base grande cargada", () => {
  test("un nombre corto prefiere tu ejercicio sobre los de la base", () => {
    const ejercicios: EjercicioImportable[] = [
      { id: 1, nombre: "Press de banca", unidadIngreso: "kg", deBase: false },
      { id: 2, nombre: "Press de banca con barra agarre medio", unidadIngreso: "kg", deBase: true },
      { id: 3, nombre: "Press de banca agarre cerrado", unidadIngreso: "kg", deBase: true },
    ];
    expect(buscarEjercicio("banca", ejercicios)).toEqual({ ejercicio: ejercicios[0], mensaje: "" });
  });
  test("si solo calzan los de la base pide más nombre", () => {
    const ejercicios: EjercicioImportable[] = [
      { id: 2, nombre: "Curl araña", unidadIngreso: "lb", deBase: true },
      { id: 3, nombre: "Curl Zottman", unidadIngreso: "lb", deBase: true },
    ];
    const { ejercicio, mensaje } = buscarEjercicio("curl", ejercicios);
    expect(ejercicio).toBeNull();
    expect(mensaje).toContain("varios");
  });
});
