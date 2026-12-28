// Peso corporal: validar lo que se escribe y resumir el historial. En la v1 esto estaba dentro de app.py.
// Va siempre en kg, con un registro por día.
import { fechaParaMostrar } from "./fechas";
import { formatearPeso, redondear } from "./unidades";

export const PESO_MINIMO = 20; // los mismos límites que la v1: atajan errores de tipeo (6,38 o 638)
export const PESO_MAXIMO = 300;

export type HistorialPeso = [fecha: string, pesoKg: number][]; // del más antiguo al más reciente

export function pesoValido(pesoKg: number | null): pesoKg is number {
  return pesoKg !== null && pesoKg >= PESO_MINIMO && pesoKg <= PESO_MAXIMO;
}

/** Con qué peso parte el campo: el de ese día; si no hay, el último registrado; si no hay ninguno, vacío. */
export function pesoInicial(historial: HistorialPeso, fecha: string): number | null {
  return historial.find(([f]) => f === fecha)?.[1] ?? historial.at(-1)?.[1] ?? null;
}

/** "Último: 64,2 kg (20/12/2026)", o null si no hay registros. */
export function ultimoRegistro(historial: HistorialPeso): string | null {
  const ultimo = historial.at(-1);
  return ultimo ? `Último: ${formatearPeso(ultimo[1], "kg")} (${fechaParaMostrar(ultimo[0])})` : null;
}

/** "+0,4 kg desde el 01/12/2026", o null si hay menos de 2 registros. */
export function cambioDesdeElPrimero(historial: HistorialPeso): string | null {
  const primero = historial[0];
  const ultimo = historial.at(-1);
  if (!primero || !ultimo || historial.length < 2) return null;
  const cambio = redondear(ultimo[1] - primero[1], 1);
  const signo = cambio > 0 ? "+" : cambio < 0 ? "−" : "";
  return `${signo}${Math.abs(cambio).toFixed(1).replace(".", ",")} kg desde el ${fechaParaMostrar(primero[0])}`;
}
