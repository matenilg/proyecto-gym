import { describe, expect, test } from "vitest";
import { cambioDesdeElPrimero, type HistorialPeso, pesoInicial, pesoValido, ultimoRegistro } from "./pesoCorporal";

const HISTORIAL: HistorialPeso = [
  ["2026-12-01", 63.8],
  ["2026-12-20", 64.2],
];

describe("peso corporal", () => {
  test.each([
    [63.8, true],
    [20, true],
    [300, true],
    [6.38, false],
    [638, false],
    [null, false],
  ])("%s kg: válido = %s", (peso, esperado) => expect(pesoValido(peso)).toBe(esperado));

  test("el campo parte con el peso de ese día, si no con el último, si no vacío", () => {
    expect(pesoInicial(HISTORIAL, "2026-12-01")).toBe(63.8);
    expect(pesoInicial(HISTORIAL, "2026-12-28")).toBe(64.2);
    expect(pesoInicial([], "2026-12-28")).toBeNull();
  });

  test("último registro, con año", () => {
    expect(ultimoRegistro(HISTORIAL)).toBe("Último: 64,2 kg (20/12/2026)");
    expect(ultimoRegistro([])).toBeNull();
  });

  test("cambio desde el primero: subir, bajar, igual y con un solo registro", () => {
    expect(cambioDesdeElPrimero(HISTORIAL)).toBe("+0,4 kg desde el 01/12/2026");
    expect(cambioDesdeElPrimero([...HISTORIAL, ["2026-12-28", 63]])).toBe("−0,8 kg desde el 01/12/2026");
    expect(cambioDesdeElPrimero([...HISTORIAL, ["2026-12-28", 63.8]])).toBe("0,0 kg desde el 01/12/2026");
    expect(cambioDesdeElPrimero(HISTORIAL.slice(0, 1))).toBeNull();
  });
});
