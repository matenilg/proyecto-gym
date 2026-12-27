// Series de calentamiento sugeridas antes de la primera serie de trabajo. Traducción de v1/calentamiento.py.
//
// Esquema: 2 series de aproximación, al 40 % y al 80 % del peso de trabajo de hoy.
// Ribeiro 2020: ese calentamiento progresivo rindió mejor que uno con pocas reps y poco peso.
// Detalle en documentacion/FUENTES.md. Solo se muestra: no se registra ni cuenta para la progresión.
import type { Equipo, TipoEjercicio } from "./equipo";

export const BARRA_KG = 20; // barra olímpica
export const ESQUEMA: [fraccion: number, repeticiones: number][] = [
  [0.4, 6],
  [0.8, 6],
];
export const REPS_SIN_LASTRE = 3; // dominadas/fondos con lastre: una serie corta sin lastre

/** Una serie de calentamiento: [pesoKg, repeticiones]. */
export type SerieCalentamiento = [pesoKg: number, repeticiones: number];

/** Al múltiplo del salto que no se pasa (con los discos o mancuernas que existen). */
function haciaAbajo(pesoKg: number, saltoKg: number): number {
  // Se redondea el cociente a 6 decimales antes de truncar: 45 / 5 puede dar 8,999999… por cómo se guardan los decimales.
  return Math.floor(Number((pesoKg / saltoKg).toFixed(6))) * saltoKg;
}

/**
 * Lista de [pesoKg, reps]. Vacía si no corresponde.
 * - Solo en compuestos (en aislados el primer ejercicio compuesto ya calentó la zona).
 * - Barra: nunca menos que la barra sola.
 * - Peso corporal + lastre: una serie sin lastre (peso 0 = solo el cuerpo).
 * - La serie al 80 % no pasa de las reps mínimas del rango (en fuerza, 3).
 * - Se descartan series repetidas o que igualen el peso de trabajo.
 */
export function seriesCalentamiento(
  pesoTrabajoKg: number,
  saltoKg: number,
  repMin: number,
  equipo: Equipo,
  tipo: TipoEjercicio,
): SerieCalentamiento[] {
  if (tipo !== "compuesto" || pesoTrabajoKg <= 0) return [];
  if (equipo === "Peso corporal + lastre") return [[0, REPS_SIN_LASTRE]];
  const minimo = equipo === "Barra" ? BARRA_KG : saltoKg;
  const series: SerieCalentamiento[] = [];
  for (const [fraccion, repsEsquema] of ESQUEMA) {
    const peso = Math.max(minimo, haciaAbajo(pesoTrabajoKg * fraccion, saltoKg));
    const reps = fraccion > 0.5 ? Math.min(repsEsquema, repMin) : repsEsquema;
    const anterior = series.at(-1)?.[0] ?? 0;
    if (anterior + 1e-6 < peso && peso < pesoTrabajoKg - 1e-6) series.push([peso, reps]);
  }
  return series;
}

// Descanso después de cada serie de calentamiento (convención, sin estudio detrás):
// corto entre las de calentamiento y un poco más antes de la primera serie de trabajo.
export const DESCANSO_ENTRE_SERIES_SEG = 60;
export const DESCANSO_ANTES_DEL_TRABAJO_SEG = 90;

/** Segundos de descanso después de la serie de calentamiento `indice` (desde 0) de `total`. */
export function descansoDespues(indice: number, total: number): number {
  return indice === total - 1 ? DESCANSO_ANTES_DEL_TRABAJO_SEG : DESCANSO_ENTRE_SERIES_SEG;
}
