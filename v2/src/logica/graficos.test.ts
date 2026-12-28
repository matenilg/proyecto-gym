import { describe, expect, test } from "vitest";
import { armarGrafico, fechasDelEje, marcasDelEje, puntoMasCercano, rangoEje } from "./graficos";

const MEDIDAS = { ancho: 340, alto: 180, izquierda: 40, derecha: 20, arriba: 10, abajo: 30 };

describe("rango del eje Y", () => {
  test("se ajusta a los datos, con margen, y no parte en 0", () => {
    const [minimo, maximo] = rangoEje([80, 81, 82]);
    expect(minimo).toBeCloseTo(79.7);
    expect(maximo).toBeCloseTo(82.3);
  });
  test("con valores iguales la línea queda al medio", () => {
    expect(rangoEje([60, 60, 60])).toEqual([57, 63]);
  });
  test("todo en 0 (dominadas sin lastre) no da un rango vacío", () => {
    expect(rangoEje([0, 0])).toEqual([-1, 1]);
  });
});

describe("rótulos", () => {
  test("como máximo 4 fechas, de la primera a la última", () => {
    const fechas = Array.from({ length: 10 }, (_, i) => `2026-12-${String(i + 10)}`);
    expect(fechasDelEje(fechas)).toEqual(["2026-12-10", "2026-12-13", "2026-12-16", "2026-12-19"]);
  });
  test("con pocas fechas van todas, ordenadas y sin repetir", () => {
    expect(fechasDelEje(["2027-01-02", "2026-12-26", "2026-12-26"])).toEqual(["2026-12-26", "2027-01-02"]);
  });
  test("marcas en números redondos dentro del rango", () => {
    expect(marcasDelEje(57, 63)).toEqual([58, 60, 62]);
    expect(marcasDelEje(59.25, 65.75)).toEqual([60, 62, 64]);
  });
  test("las repeticiones nunca se rotulan con decimales", () => {
    expect(marcasDelEje(19.85, 21.15, true)).toEqual([20, 21]);
    expect(marcasDelEje(13, 22, true).every(Number.isInteger)).toBe(true);
  });
});

describe("posición de los puntos", () => {
  test("X es proporcional al tiempo y más valor queda más arriba", () => {
    const { puntos } = armarGrafico(
      [
        { fecha: "2027-01-05", valor: 70 },
        { fecha: "2026-12-26", valor: 60 },
        { fecha: "2026-12-28", valor: 65 },
      ],
      MEDIDAS,
    );
    expect(puntos.map((p) => p.fecha)).toEqual(["2026-12-26", "2026-12-28", "2027-01-05"]);
    expect(puntos.map((p) => Math.round(p.x))).toEqual([40, 96, 320]); // 2 de 10 días = 20 % del ancho
    const [a, b, c] = puntos.map((p) => p.y) as [number, number, number];
    expect(a > b && b > c).toBe(true);
    expect(c).toBeGreaterThan(MEDIDAS.arriba);
    expect(a).toBeLessThan(MEDIDAS.alto - MEDIDAS.abajo);
  });
  test("dos fechas muy juntas no se pisan: queda la más reciente", () => {
    const datos = ["2026-10-01", "2026-12-25", "2026-12-26"].map((fecha) => ({ fecha, valor: 60 }));
    expect(armarGrafico(datos, MEDIDAS).fechasX.map((f) => f.fecha)).toEqual(["2026-10-01", "2026-12-26"]);
  });
  test("sin datos, o con uno solo, no falla", () => {
    expect(armarGrafico([], MEDIDAS).puntos).toEqual([]);
    expect(armarGrafico([{ fecha: "2026-12-26", valor: 60 }], MEDIDAS).puntos[0]?.x).toBe(180);
  });
  test("al tocar se elige el punto más cercano", () => {
    const puntos = [{ x: 40 }, { x: 96 }, { x: 320 }];
    expect([0, 70, 200, 999].map((x) => puntoMasCercano(puntos, x))).toEqual([0, 1, 1, 2]);
  });
});
