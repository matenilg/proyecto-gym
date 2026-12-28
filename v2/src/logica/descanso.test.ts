import { describe, expect, test } from "vitest";
import { ajustar, avance, debeAvisar, formatoReloj, iniciarDescanso, restante, SEGUNDOS_SI_FALTA } from "./descanso";

const T0 = 1_000_000; // un "ahora" cualquiera, en milisegundos
const seg = (s: number) => T0 + s * 1000;

describe("temporizador de descanso", () => {
  test("cuenta hacia atrás, redondeando hacia arriba", () => {
    const e = iniciarDescanso(180, T0);
    expect(restante(e, T0)).toBe(180);
    expect(restante(e, seg(19.1))).toBe(161);
    expect(restante(e, seg(200))).toBe(0); // nunca negativo
  });
  test("sin dato del modo usa 90 s", () => {
    expect(iniciarDescanso(null, T0).total).toBe(SEGUNDOS_SI_FALTA);
  });
  test("la barra avanza de 0 a 1", () => {
    const e = iniciarDescanso(120, T0);
    expect(avance(e, T0)).toBe(0);
    expect(avance(e, seg(60))).toBe(0.5);
    expect(avance(e, seg(500))).toBe(1);
  });
  test("−30 s no deja el fin en el pasado", () => {
    const e = ajustar(iniciarDescanso(20, T0), -30, T0);
    expect(restante(e, T0)).toBe(0);
  });
  test("+30 s después de terminar vuelve a avisar", () => {
    const terminado = { ...iniciarDescanso(60, T0), avisado: true };
    const e = ajustar(terminado, 30, seg(70));
    expect(restante(e, seg(70))).toBe(30);
    expect(e.avisado).toBe(false);
  });
  test("avisa una sola vez, al terminar", () => {
    const e = iniciarDescanso(60, T0);
    expect(debeAvisar(e, seg(59))).toBe(false);
    expect(debeAvisar(e, seg(60))).toBe(true);
    expect(debeAvisar({ ...e, avisado: true }, seg(61))).toBe(false);
  });
  test("no avisa de un descanso que terminó hace rato ni de uno saltado", () => {
    const e = iniciarDescanso(60, T0);
    expect(debeAvisar(e, seg(60 + 120))).toBe(false);
    expect(debeAvisar({ ...e, saltado: true }, seg(60))).toBe(false);
  });
  test("formato del reloj", () => {
    expect(formatoReloj(161)).toBe("2:41");
    expect(formatoReloj(60)).toBe("1:00");
    expect(formatoReloj(5)).toBe("0:05");
  });
});
