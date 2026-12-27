// Regla de progresión: doble progresión. Traducción de progresion.py (v1).
// Lógica pura: no sabe nada de la interfaz ni de la base de datos. Todos los pesos están en kg.

import { formatearPeso, redondear, type Unidad } from "./unidades";

export const SESIONES_PARA_ESTANCAMIENTO = 4;

// En Python eran @dataclass; en TypeScript, un "type" describe la forma del objeto.
export type Serie = { pesoKg: number; repeticiones: number; rir: number };

export type ConfigEjercicio = {
  repMin: number;
  repMax: number;
  incrementoKg: number;
  rirMin?: number; // RIR mínimo para subir de peso (RIR 4+ también sube). Por defecto 1.
  unidad?: Unidad; // solo para escribir el motivo; los cálculos son siempre en kg. Por defecto "kg".
};

export type Accion = "subir" | "mantener" | "bajar" | "estancado";

export type Sugerencia = { accion: Accion; pesoKg: number; motivo: string };

/** Una sesión es la lista de series efectivas de un ejercicio en un día. */
export type Sesion = Serie[];

/** Atajo para crear una serie: serie(60, 10, 2). */
export const serie = (pesoKg: number, repeticiones: number, rir: number): Serie => ({ pesoKg, repeticiones, rir });

// ---------- Funciones de apoyo ----------

export function pesoDeSesion(sesion: Sesion): number {
  // Se asume el mismo peso en todas las series; si no, manda el más alto.
  return Math.max(...sesion.map((s) => s.pesoKg));
}

/** [12, 11, 10] -> "12/11/10". */
export function repeticionesTexto(sesion: Sesion): string {
  return sesion.map((s) => s.repeticiones).join("/");
}

/** "60 kg × 10/9/8 · RIR 2/2/1" (el RIR 4 se muestra como 4+). */
export function resumenSesion(sesion: Sesion, unidad: Unidad = "kg"): string {
  const rirs = sesion.map((s) => (s.rir >= 4 ? "4+" : String(s.rir))).join("/");
  return `${formatearPeso(pesoDeSesion(sesion), unidad)} × ${repeticionesTexto(sesion)} · RIR ${rirs}`;
}

export function totalRepeticiones(sesion: Sesion): number {
  return sesion.reduce((suma, s) => suma + s.repeticiones, 0);
}

export function todasEnElTope(sesion: Sesion, config: ConfigEjercicio): boolean {
  return sesion.every((s) => s.repeticiones >= config.repMax);
}

export function primeraBajoElMinimo(sesion: Sesion, config: ConfigEjercicio): boolean {
  // Solo cuenta la primera serie: las siguientes bajan por fatiga.
  return sesion[0].repeticiones < config.repMin;
}

/** Mejora = más peso, o el mismo peso con más repeticiones totales. */
export function huboMejora(anterior: Sesion, actual: Sesion): boolean {
  const pesoAnterior = pesoDeSesion(anterior);
  const pesoActual = pesoDeSesion(actual);
  if (pesoActual > pesoAnterior) return true;
  if (pesoActual === pesoAnterior) return totalRepeticiones(actual) > totalRepeticiones(anterior);
  return false;
}

/** Las sesiones desde la última vez que bajó el peso (incluida esa). Si nunca bajó, todas. */
export function desdeLaUltimaBajada(historial: Sesion[]): Sesion[] {
  for (let i = historial.length - 1; i > 0; i--) {
    if (pesoDeSesion(historial[i]) < pesoDeSesion(historial[i - 1])) return historial.slice(i);
  }
  return historial;
}

/**
 * True si las últimas N sesiones no mejoraron respecto a la anterior a cada una.
 * Bajar de peso reinicia el conteo: es una decisión, no una falta de progreso.
 */
export function estaEstancado(historialCompleto: Sesion[]): boolean {
  const historial = desdeLaUltimaBajada(historialCompleto);
  if (historial.length < SESIONES_PARA_ESTANCAMIENTO + 1) return false;
  const ultimas = historial.slice(-(SESIONES_PARA_ESTANCAMIENTO + 1));
  for (let i = 0; i < SESIONES_PARA_ESTANCAMIENTO; i++) {
    if (huboMejora(ultimas[i], ultimas[i + 1])) return false;
  }
  return true;
}

/** El último peso usado que fue menor al actual (si no hay, actual - incremento). */
export function pesoPrevioMenor(historial: Sesion[], pesoActual: number, config: ConfigEjercicio): number {
  for (let i = historial.length - 1; i >= 0; i--) {
    const peso = pesoDeSesion(historial[i]);
    if (peso < pesoActual) return peso;
  }
  return redondear(pesoActual - config.incrementoKg, 2);
}

// ---------- Función principal ----------

/** Sugiere qué hacer la próxima sesión, a partir del historial (de más antigua a más reciente). */
export function sugerirProximaSesion(historial: Sesion[], config: ConfigEjercicio): Sugerencia {
  if (historial.length === 0) throw new Error("No hay sesiones registradas para este ejercicio.");

  const rirMin = config.rirMin ?? 1;
  const ultima = historial[historial.length - 1];
  const peso = pesoDeSesion(ultima);
  const reps = repeticionesTexto(ultima);
  const rango = `rango ${config.repMin}–${config.repMax}`;
  const fmt = (pesoKg: number) => formatearPeso(pesoKg, config.unidad ?? "kg"); // en la unidad del ejercicio

  // Regla 1: tope del rango en todas las series, sin llegar al fallo -> subir.
  if (todasEnElTope(ultima, config) && ultima.every((s) => s.rir >= rirMin)) {
    return {
      accion: "subir",
      pesoKg: redondear(peso + config.incrementoKg, 2),
      motivo: `Sube ${fmt(config.incrementoKg)}: hiciste ${reps} con al menos ${rirMin} RIR en cada serie (${rango}).`,
    };
  }

  // Regla 4: la primera serie quedó bajo el mínimo del rango.
  if (primeraBajoElMinimo(ultima, config)) {
    const penultima = historial.length >= 2 ? historial[historial.length - 2] : undefined;
    if (penultima && pesoDeSesion(penultima) === peso && primeraBajoElMinimo(penultima, config)) {
      const pesoBajo = pesoPrevioMenor(historial, peso, config);
      return {
        accion: "bajar",
        pesoKg: pesoBajo,
        motivo: `Vuelve a ${fmt(pesoBajo)}: dos sesiones seguidas bajo el mínimo con ${fmt(peso)} (última: ${reps}, ${rango}).`,
      };
    }
    return {
      accion: "mantener",
      pesoKg: peso,
      motivo: `Mantén ${fmt(peso)} una sesión más: hiciste ${reps}, la primera serie quedó bajo el mínimo del ${rango}. Si se repite, toca bajar.`,
    };
  }

  // Regla 5: estancamiento.
  if (estaEstancado(historial)) {
    return {
      accion: "estancado",
      pesoKg: peso,
      motivo: `${SESIONES_PARA_ESTANCAMIENTO} sesiones seguidas sin mejora. Revisa sueño, comida y descanso, o baja un poco el peso.`,
    };
  }

  // Regla 3: llegó al tope pero al fallo (RIR 0) -> mantener.
  if (todasEnElTope(ultima, config)) {
    return {
      accion: "mantener",
      pesoKg: peso,
      motivo: `Mantén ${fmt(peso)}: llegaste al tope (${reps}) pero al fallo. Sube cuando lo logres con al menos ${rirMin} RIR.`,
    };
  }

  // Regla 2: dentro del rango -> mantener y sumar repeticiones.
  return {
    accion: "mantener",
    pesoKg: peso,
    motivo: `Mantén ${fmt(peso)} e intenta sumar repeticiones: hiciste ${reps} (${rango}).`,
  };
}

/**
 * Con cuántas repeticiones se prellena el formulario.
 * - Ya hay series hoy: las de la última de hoy.
 * - La sugerencia cambia el peso (subir o bajar): el mínimo del rango.
 * - Si no: las de la PRIMERA serie de la sesión anterior (la más fresca).
 * - Sin historial: el mínimo del rango.
 */
export function repeticionesIniciales(
  seriesDeHoy: Serie[],
  sesionAnterior: Sesion | null,
  accion: Accion | null,
  repMin: number,
): number {
  if (seriesDeHoy.length > 0) return seriesDeHoy[seriesDeHoy.length - 1].repeticiones;
  if (accion === "subir" || accion === "bajar" || !sesionAnterior || sesionAnterior.length === 0) return repMin;
  return sesionAnterior[0].repeticiones;
}
