// Con qué valores parte el formulario de Registrar. Traducción de la lógica de v1/app.py
// (peso_inicial_kg, reps_iniciales, rir_inicial), separada de la pantalla para poder probarla.
import { repeticionesIniciales, type Serie, type Sesion, type Sugerencia } from "./progresion";

export const RIR_POR_DEFECTO = 2;

export type ValoresIniciales = { pesoKg: number; repeticiones: number; rir: number };

/**
 * - Peso: la última serie de hoy; si no hay, el sugerido; si no hay sugerencia, la última serie registrada.
 * - Repeticiones: regla probada en progresion (repeticionesIniciales).
 * - RIR: el de la última serie registrada, o 2.
 */
export function valoresIniciales(d: {
  seriesDeHoy: Serie[];
  sugerencia: Sugerencia | null;
  ultima: Serie | null;
  anterior: Sesion | null;
  repMin: number;
}): ValoresIniciales {
  const deHoy = d.seriesDeHoy.at(-1);
  const pesoKg = deHoy?.pesoKg ?? d.sugerencia?.pesoKg ?? d.ultima?.pesoKg ?? 0;
  return {
    pesoKg,
    repeticiones: repeticionesIniciales(d.seriesDeHoy, d.anterior, d.sugerencia?.accion ?? null, d.repMin),
    rir: d.ultima?.rir ?? RIR_POR_DEFECTO,
  };
}
