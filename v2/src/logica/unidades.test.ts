// Mismos casos que tests/test_configuracion.py (v1), más los del redondeo.
import { describe, expect, it } from "vitest";
import { aKg, desdeKg, formatearPeso, kgALb, lbAKg, redondear } from "./unidades";

describe("kg <-> lb", () => {
  it("10 lb en kg", () => {
    expect(lbAKg(10)).toBeCloseTo(4.536, 3);
  });

  it("ida y vuelta lb -> kg -> lb", () => {
    expect(kgALb(lbAKg(25))).toBeCloseTo(25);
  });

  it("aKg y desdeKg ida y vuelta", () => {
    expect(desdeKg(aKg(45, "lb"), "lb")).toBe(45);
    expect(aKg(60, "kg")).toBe(60);
  });
});

describe("formatearPeso", () => {
  it.each([
    [60.0, "kg", "60 kg"],
    [62.5, "kg", "62,5 kg"],
    [lbAKg(15), "lb", "15 lb"],
    [lbAKg(27.5), "lb", "27,5 lb"],
  ] as const)("%s %s -> %s", (kg, unidad, texto) => {
    expect(formatearPeso(kg, unidad)).toBe(texto);
  });
});

describe("redondear (igual que round() de Python)", () => {
  it("empates al número par", () => {
    expect(redondear(2.5)).toBe(2);
    expect(redondear(3.5)).toBe(4);
    expect(redondear(0.125, 2)).toBe(0.12); // round(0.125, 2) == 0.12 en Python
  });

  it("lo que no es empate redondea normal", () => {
    expect(redondear(62.4999, 2)).toBe(62.5);
    expect(redondear(13.6078, 2)).toBe(13.61);
    expect(redondear(-1.26, 1)).toBe(-1.3);
  });
});
