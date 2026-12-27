// Métricas derivadas de las series: 1RM estimado (fórmula de Epley) y hora/duración de la sesión.
// Lógica pura, sin interfaz ni base de datos. Todo en kg. Traducción de v1/metricas.py.
//
// El 1RM estimado es eso, una estimación: se vuelve poco precisa sobre ~10 repeticiones.
// Sirve para ver la TENDENCIA de un mismo ejercicio, no como número exacto.
import type { Serie, Sesion } from "./progresion";

/** 1RM estimado = peso x (1 + reps / 30). Con 1 repetición, el 1RM es ese peso. */
export function epley(pesoKg: number, repeticiones: number): number {
  if (repeticiones <= 1) return pesoKg;
  return pesoKg * (1 + repeticiones / 30);
}

export type OpcionesE1rm = {
  /** Peso corporal, en ejercicios donde se registra solo el lastre. */
  cargaExtraKg?: number;
  /** 2 si se usan dos mancuernas (se registra el peso de una). */
  factor?: number;
  /** Epley supone series al fallo; con RIR 2, hiciste 8 pero podías 10: se usan reps + RIR. */
  ajustarRir?: boolean;
};

/** 1RM estimado de una serie. */
export function e1rmSerie(s: Serie, { cargaExtraKg = 0, factor = 1, ajustarRir = true }: OpcionesE1rm = {}): number {
  const carga = s.pesoKg * factor + cargaExtraKg;
  const repeticiones = s.repeticiones + (ajustarRir ? s.rir : 0);
  return epley(carga, repeticiones);
}

/** El de la mejor serie de la sesión. */
export function e1rmSesion(sesion: Sesion, opciones: OpcionesE1rm = {}): number {
  return Math.max(...sesion.map((s) => e1rmSerie(s, opciones)));
}

/** Registro de peso corporal: [fecha "AAAA-MM-DD", kg], ordenado por fecha. */
export type RegistroPeso = [fecha: string, pesoKg: number];

/**
 * Peso corporal a usar en esa fecha: el último registrado antes o ese día.
 * Si no hay ninguno anterior, el primero registrado (mejor aproximación disponible).
 * null si nunca se registró.
 */
export function pesoCorporalPara(fecha: string, historial: RegistroPeso[]): number | null {
  const primero = historial[0];
  if (!primero) return null;
  const anteriores = historial.filter(([f]) => f <= fecha); // las fechas ISO se comparan bien como texto
  return anteriores.at(-1)?.[1] ?? primero[1];
}

export type EjercicioParaE1rm = { mancuernas: number; sumaPesoCorporal: boolean };
export type Punto1rm = { fecha: string; e1rmKg: number };

/**
 * Un punto por sesión, para el gráfico. En ejercicios que suman el peso corporal, sin
 * ningún peso corporal registrado no se puede calcular y devuelve [].
 */
export function progreso1rm(
  sesiones: [fecha: string, series: Sesion][],
  ejercicio: EjercicioParaE1rm,
  historialPesoCorporal: RegistroPeso[],
): Punto1rm[] {
  const factor = ejercicio.mancuernas === 2 ? 2 : 1;
  const puntos: Punto1rm[] = [];
  for (const [fecha, series] of sesiones) {
    let cargaExtraKg = 0;
    if (ejercicio.sumaPesoCorporal) {
      const peso = pesoCorporalPara(fecha, historialPesoCorporal);
      if (peso === null) return [];
      cargaExtraKg = peso;
    }
    puntos.push({ fecha, e1rmKg: e1rmSesion(series, { cargaExtraKg, factor }) });
  }
  return puntos;
}

// ---------- Hora y duración de la sesión ----------

const dosDigitos = (n: number) => String(n).padStart(2, "0");

/**
 * Fecha ("AAAA-MM-DD") y hora ("HH:MM") locales de un momento.
 *
 * En la v1 hacía falta porque Python en el navegador tiene el reloj en UTC. En JavaScript el navegador
 * ya conoce la zona horaria: por defecto se usa la suya. desfaseMin sigue la convención de JavaScript
 * (getTimezoneOffset): minutos que hay que SUMAR a la hora local para llegar a UTC (Chile, UTC-3 -> 180).
 * Se puede pasar a mano para probar sin depender de la zona del equipo.
 */
export function fechaYHoraLocal(
  momento: Date,
  desfaseMin = momento.getTimezoneOffset(),
): { fecha: string; hora: string } {
  const local = new Date(momento.getTime() - desfaseMin * 60_000); // se leen sus campos "UTC" como hora local
  const fecha = `${local.getUTCFullYear()}-${dosDigitos(local.getUTCMonth() + 1)}-${dosDigitos(local.getUTCDate())}`;
  return { fecha, hora: `${dosDigitos(local.getUTCHours())}:${dosDigitos(local.getUTCMinutes())}` };
}

const aMinutos = (hora: string) => {
  const [h = 0, m = 0] = hora.split(":").map(Number);
  return h * 60 + m;
};

/** "18:05 – 19:17 · 1 h 12 min" a partir de las horas de las series ("HH:MM"). null si no hay. */
export function resumenHorario(horas: string[]): string | null {
  if (horas.length === 0) return null;
  const ordenadas = [...horas].sort(); // "HH:MM" se ordena bien como texto
  const inicio = ordenadas[0] as string;
  const fin = ordenadas.at(-1) as string;
  if (inicio === fin) return `desde las ${inicio}`;
  const minutos = aMinutos(fin) - aMinutos(inicio);
  const duracion = minutos >= 60 ? `${Math.floor(minutos / 60)} h ${dosDigitos(minutos % 60)} min` : `${minutos} min`;
  return `${inicio} – ${fin} · ${duracion}`;
}
