import { describe, expect, test } from "vitest";
import { serie } from "./progresion";
import { valoresIniciales } from "./registro";

const base = { seriesDeHoy: [], sugerencia: null, ultima: null, anterior: null, repMin: 6 };
const subir = { accion: "subir" as const, pesoKg: 65, motivo: "" };

describe("valores iniciales del formulario", () => {
  test("primera vez: peso 0, reps mínimas y RIR 2", () => {
    expect(valoresIniciales(base)).toEqual({ pesoKg: 0, repeticiones: 6, rir: 2 });
  });
  test("sin series hoy: el peso sugerido", () => {
    const anterior = [serie(60, 10, 1)];
    const v = valoresIniciales({ ...base, sugerencia: subir, ultima: serie(60, 10, 1), anterior });
    expect(v).toEqual({ pesoKg: 65, repeticiones: 6, rir: 1 }); // al subir, parte desde el mínimo
  });
  test("con series hoy: repite la última de hoy", () => {
    const hoy = [serie(65, 8, 2), serie(65, 7, 1)];
    const v = valoresIniciales({ ...base, seriesDeHoy: hoy, sugerencia: subir, ultima: serie(65, 7, 1) });
    expect(v).toEqual({ pesoKg: 65, repeticiones: 7, rir: 1 });
  });
  test("sin sugerencia pero con historial: la última serie", () => {
    expect(valoresIniciales({ ...base, ultima: serie(40, 12, 3) }).pesoKg).toBe(40);
  });
});
