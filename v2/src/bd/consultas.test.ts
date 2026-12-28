import { afterEach, beforeEach, describe, expect, test } from "vitest";
import { serie } from "../logica/progresion";
import * as bd from "./bd";
import { cargarConfiguracion } from "./carga";
import { datosParaProgreso, datosParaRegistrar } from "./consultas";
import { baseVacia } from "./enMemoria";

let con: bd.BD;
let banca: number;
beforeEach(() => {
  con = baseVacia();
  cargarConfiguracion(con);
  banca = bd.idDeEjercicio(con, "Press de banca") ?? -1;
});
afterEach(() => con.close());

const registrar = (fecha: string, series: [number, number, number][], hora: string | null = null) => {
  const sesion = bd.sesionDeFecha(con, fecha);
  for (const [p, r, rir] of series) bd.registrarSerie(con, sesion, banca, p, r, rir, hora);
};

describe("datos para Registrar", () => {
  test("primera vez: sin sugerencia ni sesión anterior", () => {
    const d = datosParaRegistrar(con, banca, "2026-12-27");
    expect(d.ejercicio.nombre).toBe("Press de banca");
    expect([d.sugerencia, d.anterior, d.hoy]).toEqual([null, null, []]);
    expect(d.iniciales).toEqual({ pesoKg: 0, repeticiones: 6, rir: 2 });
    expect(d.parametros).toMatchObject({ modo: "hipertrofia", descansoSeg: 180 });
  });
  test("sugiere con lo anterior a la fecha, sin contar lo de hoy", () => {
    registrar("2026-12-22", [
      [60, 10, 2],
      [60, 10, 1],
      [60, 10, 1],
    ]);
    registrar("2026-12-27", [[65, 8, 2]], "18:05");
    const d = datosParaRegistrar(con, banca, "2026-12-27");
    expect(d.sugerencia).toMatchObject({ accion: "subir", pesoKg: 65 });
    expect(d.anterior?.[0]).toBe("2026-12-22");
    expect(d.hoy.map((s) => s.serie)).toEqual([serie(65, 8, 2)]);
    expect(d.horas).toEqual(["18:05"]);
    expect(d.iniciales).toEqual({ pesoKg: 65, repeticiones: 8, rir: 2 }); // repite la última de hoy
  });
  test("el motivo se escribe en la unidad pedida", () => {
    registrar("2026-12-22", [[60, 10, 2]]);
    expect(datosParaRegistrar(con, banca, "2026-12-27", "lb").sugerencia?.motivo).toContain("lb");
  });
  test("ejercicio inexistente da error", () => {
    expect(() => datosParaRegistrar(con, 99999, "2026-12-27")).toThrow(/No existe/);
  });
});

describe("datos para Progreso", () => {
  test("una fila por sesión: peso, repeticiones totales y 1RM de la mejor serie", () => {
    registrar("2026-12-26", [[65, 8, 2]]);
    registrar("2026-12-22", [
      [60, 10, 2],
      [60, 9, 1],
    ]);
    const { sesiones } = datosParaProgreso(con, banca);
    expect(sesiones.map(({ fecha, pesoKg, repsTotal }) => [fecha, pesoKg, repsTotal])).toEqual([
      ["2026-12-22", 60, 19],
      ["2026-12-26", 65, 8],
    ]);
    expect(sesiones[0]?.e1rmKg).toBeCloseTo(84); // 60 x (1 + 12/30)
  });
  test("dominadas: sin peso corporal registrado no hay 1RM; con él, se suma al lastre", () => {
    const pullUp = bd.idDeEjercicio(con, "Pull-up") ?? -1;
    bd.registrarSerie(con, bd.sesionDeFecha(con, "2026-12-22"), pullUp, 0, 8, 2, null);
    expect(datosParaProgreso(con, pullUp).sesiones[0]?.e1rmKg).toBeNull();
    bd.guardarPesoCorporal(con, "2026-12-20", 60);
    expect(datosParaProgreso(con, pullUp).sesiones[0]?.e1rmKg).toBeCloseTo(80); // 60 x (1 + 10/30)
  });
  test("sin series, lista vacía; ejercicio inexistente, error", () => {
    expect(datosParaProgreso(con, banca).sesiones).toEqual([]);
    expect(() => datosParaProgreso(con, 99999)).toThrow(/No existe/);
  });
});
