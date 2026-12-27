// Mismos casos que v1/tests/test_metricas.py.
import { describe, expect, test } from "vitest";
import {
  e1rmSerie,
  e1rmSesion,
  epley,
  fechaYHoraLocal,
  pesoCorporalPara,
  progreso1rm,
  type RegistroPeso,
  resumenHorario,
} from "./metricas";
import { type Sesion, serie } from "./progresion";

describe("fórmula de Epley", () => {
  test("100 x 10", () => expect(epley(100, 10)).toBeCloseTo(133.33, 2)); // 100 x (1 + 10/30)
  test("con una repetición es el mismo peso", () => expect(epley(100, 1)).toBe(100));
});

describe("por serie", () => {
  test("el RIR cuenta como repeticiones que faltaban", () => {
    // 100 x 8 con RIR 2 ~ 10 repeticiones al fallo.
    expect(e1rmSerie(serie(100, 8, 2))).toBeCloseTo(epley(100, 10));
  });
  test("sin ajustar por RIR", () => {
    expect(e1rmSerie(serie(100, 8, 2), { ajustarRir: false })).toBeCloseTo(epley(100, 8));
  });
  test("dos mancuernas usa el peso total", () => {
    expect(e1rmSerie(serie(20, 10, 0), { factor: 2 })).toBeCloseTo(epley(40, 10)); // 20 kg x 2
  });
  test("peso corporal más lastre", () => {
    // Pull-up: 64 kg de peso corporal + 5 kg de lastre.
    expect(e1rmSerie(serie(5, 8, 0), { cargaExtraKg: 64 })).toBeCloseTo(epley(69, 8));
  });
  test("la sesión usa la mejor serie", () => {
    expect(e1rmSesion([serie(100, 10, 0), serie(100, 8, 0), serie(105, 6, 0)])).toBeCloseTo(epley(100, 10));
  });
});

const HISTORIAL_PC: RegistroPeso[] = [
  ["2026-12-01", 63.8],
  ["2026-12-15", 64.2],
];

describe("peso corporal de referencia", () => {
  test("el más reciente anterior o igual", () => {
    expect(pesoCorporalPara("2026-12-10", HISTORIAL_PC)).toBe(63.8);
    expect(pesoCorporalPara("2026-12-15", HISTORIAL_PC)).toBe(64.2);
    expect(pesoCorporalPara("2026-12-20", HISTORIAL_PC)).toBe(64.2);
  });
  test("si no hay anterior usa el primero", () => expect(pesoCorporalPara("2026-11-20", HISTORIAL_PC)).toBe(63.8));
  test("sin registros", () => expect(pesoCorporalPara("2026-12-10", [])).toBeNull());
});

describe("progreso para el gráfico", () => {
  const SESIONES: [string, Sesion][] = [
    ["2026-12-03", [serie(5, 8, 2)]],
    ["2026-12-17", [serie(7.5, 8, 2)]],
  ];
  const pullUp = { mancuernas: 0, sumaPesoCorporal: true };

  test("con peso corporal", () => {
    const puntos = progreso1rm(SESIONES, pullUp, HISTORIAL_PC);
    expect(puntos.map((p) => p.fecha)).toEqual(["2026-12-03", "2026-12-17"]);
    expect(puntos[0]?.e1rmKg).toBeCloseTo(epley(63.8 + 5, 10));
    expect(puntos[1]?.e1rmKg).toBeCloseTo(epley(64.2 + 7.5, 10));
  });
  test("sin peso corporal registrado queda vacío", () => expect(progreso1rm(SESIONES, pullUp, [])).toEqual([]));
  test("un ejercicio normal no necesita peso corporal", () => {
    const banca = { mancuernas: 0, sumaPesoCorporal: false };
    const puntos = progreso1rm([["2026-12-03", [serie(60, 10, 0)]]], banca, []);
    expect(puntos[0]?.e1rmKg).toBeCloseTo(80); // 60 x (1 + 10/30)
  });
  test("dos mancuernas: usa el peso de las dos", () => {
    const curl = { mancuernas: 2, sumaPesoCorporal: false };
    expect(progreso1rm([["2026-12-03", [serie(10, 10, 0)]]], curl, [])[0]?.e1rmKg).toBeCloseTo(epley(20, 10));
  });
});

describe("hora de la sesión", () => {
  const utc = new Date(Date.UTC(2026, 11, 27, 0, 30)); // 00:30 UTC del 27 = 21:30 del 26 en Chile (UTC-3)

  test("en Chile de noche sigue siendo el mismo día", () => {
    expect(fechaYHoraLocal(utc, 180)).toEqual({ fecha: "2026-12-26", hora: "21:30" });
  });
  test("sin desfase usa la zona del equipo", () => {
    const esperado = fechaYHoraLocal(utc, utc.getTimezoneOffset());
    expect(fechaYHoraLocal(utc)).toEqual(esperado);
  });
  test("resumen horario", () => {
    expect(resumenHorario(["18:05", "18:40", "19:17"])).toBe("18:05 – 19:17 · 1 h 12 min");
    expect(resumenHorario(["18:05", "18:50"])).toBe("18:05 – 18:50 · 45 min");
    expect(resumenHorario(["18:05"])).toBe("desde las 18:05");
    expect(resumenHorario([])).toBeNull();
  });
});
