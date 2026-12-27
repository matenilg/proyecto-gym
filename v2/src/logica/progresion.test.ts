// Mismos casos que tests/test_progresion.py (v1), uno por uno.
import { describe, expect, it } from "vitest";
import {
  type ConfigEjercicio,
  repeticionesIniciales,
  resumenSesion,
  type Sesion,
  serie,
  sugerirProximaSesion,
} from "./progresion";
import { lbAKg } from "./unidades";

// Ejercicio de ejemplo: rango 8–12, sube de 2,5 en 2,5 kg.
const CONFIG: ConfigEjercicio = { repMin: 8, repMax: 12, incrementoKg: 2.5 };

/** Atajo: sesion(60, [12, 12, 12]) -> 3 series de 60 kg con RIR 2. */
const sesion = (peso: number, reps: number[], rir = 2): Sesion => reps.map((r) => serie(peso, r, rir));
const repetir = (s: Sesion, veces: number): Sesion[] => Array.from({ length: veces }, () => s);

describe("casos de PROYECTO.md", () => {
  it("tope en todas con RIR 2 sube peso", () => {
    const s = sugerirProximaSesion([sesion(60, [12, 12, 12], 2)], CONFIG);
    expect(s.accion).toBe("subir");
    expect(s.pesoKg).toBe(62.5);
    expect(s.motivo).toContain("12/12/12");
  });

  it("dentro del rango mantiene peso", () => {
    const s = sugerirProximaSesion([sesion(60, [10, 9, 8])], CONFIG);
    expect(s.accion).toBe("mantener");
    expect(s.pesoKg).toBe(60);
  });

  it("cuatro sesiones sin mejora marca estancado", () => {
    expect(sugerirProximaSesion(repetir(sesion(60, [10, 9, 8]), 5), CONFIG).accion).toBe("estancado");
  });
});

describe("casos borde decididos", () => {
  it("tope con RIR 0 no sube", () => {
    const s = sugerirProximaSesion([sesion(60, [12, 12, 12], 0)], CONFIG);
    expect(s.accion).toBe("mantener");
    expect(s.pesoKg).toBe(60);
  });

  it("tope con RIR alto también sube", () => {
    expect(sugerirProximaSesion([sesion(60, [12, 12, 12], 4)], CONFIG).accion).toBe("subir");
  });

  it("una serie con RIR 0 en el tope no sube", () => {
    const ultima = [serie(60, 12, 2), serie(60, 12, 1), serie(60, 12, 0)];
    expect(sugerirProximaSesion([ultima], CONFIG).accion).toBe("mantener");
  });

  it("bajo el mínimo una vez mantiene", () => {
    const s = sugerirProximaSesion([sesion(60, [12, 12, 12]), sesion(62.5, [7, 6, 6])], CONFIG);
    expect(s.accion).toBe("mantener");
    expect(s.pesoKg).toBe(62.5);
    expect(s.motivo).toContain("bajo el mínimo");
  });

  it("bajo el mínimo dos veces vuelve al peso anterior", () => {
    const historial = [sesion(60, [12, 12, 12]), sesion(62.5, [7, 6, 6]), sesion(62.5, [7, 7, 6])];
    const s = sugerirProximaSesion(historial, CONFIG);
    expect(s.accion).toBe("bajar");
    expect(s.pesoKg).toBe(60);
  });

  it("solo cuenta la primera serie para el mínimo", () => {
    const historial = [sesion(60, [12, 12, 12]), sesion(62.5, [8, 7, 6]), sesion(62.5, [8, 7, 6])];
    const s = sugerirProximaSesion(historial, CONFIG);
    expect(s.accion).toBe("mantener");
    expect(s.pesoKg).toBe(62.5);
  });

  it("bajo el mínimo dos veces sin peso anterior baja un incremento", () => {
    const s = sugerirProximaSesion([sesion(62.5, [7, 6, 6]), sesion(62.5, [7, 7, 6])], CONFIG);
    expect(s.accion).toBe("bajar");
    expect(s.pesoKg).toBe(60);
  });

  it("tres sesiones sin mejora aún no es estancamiento", () => {
    expect(sugerirProximaSesion(repetir(sesion(60, [10, 9, 8]), 4), CONFIG).accion).toBe("mantener");
  });

  it("una mejora reinicia el estancamiento", () => {
    const historial = [
      ...repetir(sesion(60, [10, 9, 8]), 3),
      sesion(60, [10, 10, 8]),
      ...repetir(sesion(60, [10, 10, 8]), 2),
    ];
    expect(sugerirProximaSesion(historial, CONFIG).accion).toBe("mantener");
  });

  it("bajar de peso reinicia el conteo de estancamiento", () => {
    const historial = [...repetir(sesion(60, [10, 9, 8]), 3), ...repetir(sesion(55, [10, 9, 8]), 2)];
    expect(sugerirProximaSesion(historial, CONFIG).accion).toBe("mantener");
  });

  it("después de bajar puede volver a estancarse", () => {
    const historial = [sesion(60, [10, 9, 8]), ...repetir(sesion(55, [10, 9, 8]), 5)];
    expect(sugerirProximaSesion(historial, CONFIG).accion).toBe("estancado");
  });

  it("incremento de mancuerna en lb", () => {
    const config: ConfigEjercicio = { repMin: 8, repMax: 12, incrementoKg: 2.268 };
    expect(sugerirProximaSesion([sesion(11.34, [12, 12, 12])], config).pesoKg).toBeCloseTo(13.61, 2);
  });

  it("motivo en la unidad del ejercicio", () => {
    const config: ConfigEjercicio = { repMin: 10, repMax: 12, incrementoKg: lbAKg(10), unidad: "lb" };
    const s = sugerirProximaSesion([sesion(lbAKg(15), [12, 12, 12])], config);
    expect(s.accion).toBe("subir");
    expect(s.motivo).toContain("Sube 10 lb");
    expect(s.motivo).not.toContain("kg");
    expect(s.pesoKg).toBeCloseTo(lbAKg(25), 2); // se sigue guardando en kg
  });

  it("resumen de sesión", () => {
    expect(resumenSesion([serie(60, 10, 2), serie(60, 9, 2), serie(60, 8, 4)])).toBe("60 kg × 10/9/8 · RIR 2/2/4+");
    expect(resumenSesion(sesion(lbAKg(15), [12, 11]))).toBe("6,8 kg × 12/11 · RIR 2/2");
    expect(resumenSesion(sesion(lbAKg(15), [12, 11]), "lb")).toBe("15 lb × 12/11 · RIR 2/2");
  });

  it("sin historial da error", () => {
    expect(() => sugerirProximaSesion([], CONFIG)).toThrow();
  });
});

describe("repeticiones con que se prellena el formulario", () => {
  const ANTERIOR = [serie(60, 9, 1), serie(60, 8, 1), serie(60, 7, 1)];

  it("con series hoy usa la última de hoy", () => {
    expect(repeticionesIniciales([serie(60, 10, 2), serie(60, 8, 1)], ANTERIOR, "mantener", 6)).toBe(8);
  });

  it("usa la primera serie de la vez anterior", () => {
    expect(repeticionesIniciales([], ANTERIOR, "estancado", 6)).toBe(9); // no la última (7)
  });

  it.each(["subir", "bajar"] as const)("al %s de peso parte en el mínimo", (accion) => {
    expect(repeticionesIniciales([], [serie(7.5, 5, 1), serie(7.5, 4, 1)], accion, 6)).toBe(6);
  });

  it("primera vez", () => {
    expect(repeticionesIniciales([], null, null, 8)).toBe(8);
  });
});
