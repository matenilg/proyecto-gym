// Mismos casos que v1/tests/test_calentamiento.py.
import { describe, expect, test } from "vitest";
import { descansoDespues, seriesCalentamiento } from "./calentamiento";
import { INC_BARRA, INC_LASTRE, INC_MANCUERNA, INC_POLEA_MAQUINA } from "./equipo";
import { kgALb, lbAKg } from "./unidades";

describe("series de calentamiento", () => {
  test("banca 60 kg", () => {
    // 40 % = 24 -> 20 (la barra); 80 % = 48 -> 45 (múltiplo de 5 que no se pasa)
    expect(seriesCalentamiento(60, INC_BARRA, 6, "Barra", "compuesto")).toEqual([
      [20, 6],
      [45, 6],
    ]);
  });
  test("sentadilla 100 kg", () => {
    expect(seriesCalentamiento(100, INC_BARRA, 6, "Barra", "compuesto")).toEqual([
      [40, 6],
      [80, 6],
    ]);
  });
  test("la barra sola no necesita calentamiento", () => {
    expect(seriesCalentamiento(20, INC_BARRA, 6, "Barra", "compuesto")).toEqual([]);
  });
  test("con peso bajo no repite series", () => {
    // 40 % y 80 % de 25 kg quedan ambos en la barra sola: una sola serie.
    expect(seriesCalentamiento(25, INC_BARRA, 6, "Barra", "compuesto")).toEqual([[20, 6]]);
  });
  test("los aislados no llevan calentamiento", () => {
    expect(seriesCalentamiento(30, INC_POLEA_MAQUINA, 10, "Polea o máquina", "aislado")).toEqual([]);
  });
  test("mancuernas en libras redondea a 5 lb", () => {
    const series = seriesCalentamiento(lbAKg(50), INC_MANCUERNA, 10, "Mancuernas", "compuesto");
    expect(series.map(([peso, reps]) => [Math.round(kgALb(peso)), reps])).toEqual([
      [20, 6],
      [40, 6],
    ]);
  });
  test("en fuerza la serie pesada no pasa del mínimo del rango", () => {
    expect(seriesCalentamiento(100, INC_BARRA, 3, "Barra", "compuesto")).toEqual([
      [40, 6],
      [80, 3],
    ]);
  });
  test("dominadas con lastre: una serie sin lastre", () => {
    expect(seriesCalentamiento(5, INC_LASTRE, 6, "Peso corporal + lastre", "compuesto")).toEqual([[0, 3]]);
  });
  test.each([0, -5])("sin peso de trabajo (%d) no hay calentamiento", (peso) => {
    expect(seriesCalentamiento(peso, INC_LASTRE, 6, "Peso corporal + lastre", "compuesto")).toEqual([]);
  });
});

test("descanso entre calentamientos y antes del trabajo", () => {
  expect([0, 1].map((i) => descansoDespues(i, 2))).toEqual([60, 90]); // la última da paso a la serie de trabajo
  expect(descansoDespues(0, 1)).toBe(90);
});
