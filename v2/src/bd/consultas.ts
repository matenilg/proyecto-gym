// Lo que necesita cada pantalla, en una sola consulta (un solo viaje al worker).

import { progreso1rm } from "../logica/metricas";
import type { Serie, Sesion } from "../logica/progresion";
import { type Sugerencia, sugerirProximaSesion } from "../logica/progresion";
import { type ValoresIniciales, valoresIniciales } from "../logica/registro";
import type { Unidad } from "../logica/unidades";
import {
  type BD,
  buscarSesion,
  configDeEjercicio,
  type EjercicioGuardado,
  historialDeEjercicio,
  historialPesoCorporal,
  horasDeFecha,
  listarEjercicios,
  type ParametrosModo,
  parametrosDelModo,
  progresoDeEjercicio,
  seriesDeSesion,
  sesionesDeEjercicio,
  ultimaSerie,
  ultimaSesion,
} from "./bd";

export type DatosRegistrar = {
  ejercicio: EjercicioGuardado;
  parametros: ParametrosModo;
  /** La sesión anterior a la fecha elegida: [fecha, series], o null si es la primera vez. */
  anterior: [string, Sesion] | null;
  /** null la primera vez (sin historial antes de esta fecha). */
  sugerencia: Sugerencia | null;
  hoy: { id: number; serie: Serie }[];
  horas: string[];
  iniciales: ValoresIniciales;
};

/**
 * Todo lo de la pestaña Registrar para un ejercicio y una fecha. La sugerencia usa solo las sesiones
 * ANTERIORES a esa fecha (lo de hoy no cuenta). unidadVista: en qué unidad se escribe el motivo.
 */
export function datosParaRegistrar(bd: BD, ejercicioId: number, fecha: string, unidadVista?: Unidad): DatosRegistrar {
  const ejercicio = listarEjercicios(bd).find((e) => e.id === ejercicioId);
  if (!ejercicio) throw new Error(`No existe el ejercicio con id ${ejercicioId}.`);
  const historial = historialDeEjercicio(bd, ejercicioId, fecha);
  const config = { ...configDeEjercicio(bd, ejercicioId), unidad: unidadVista ?? ejercicio.unidadIngreso };
  const sugerencia = historial.length > 0 ? sugerirProximaSesion(historial, config) : null;
  const anterior = ultimaSesion(bd, ejercicioId, fecha);
  const sesionId = buscarSesion(bd, fecha);
  const hoy = sesionId === null ? [] : seriesDeSesion(bd, sesionId, ejercicioId);
  return {
    ejercicio,
    parametros: parametrosDelModo(bd, ejercicioId),
    anterior,
    sugerencia,
    hoy,
    horas: horasDeFecha(bd, fecha),
    iniciales: valoresIniciales({
      seriesDeHoy: hoy.map((s) => s.serie),
      sugerencia,
      ultima: ultimaSerie(bd, ejercicioId),
      anterior: anterior?.[1] ?? null,
      repMin: ejercicio.repMin,
    }),
  };
}

export type SesionProgreso = { fecha: string; pesoKg: number; repsTotal: number; e1rmKg: number | null };

export type DatosProgreso = {
  ejercicio: EjercicioGuardado;
  /** Una por día, de la más antigua a la más reciente. e1rmKg es null si falta el peso corporal. */
  sesiones: SesionProgreso[];
};

/** Todo lo de la pestaña Progreso para un ejercicio (en kg; la pantalla convierte al mostrar). */
export function datosParaProgreso(bd: BD, ejercicioId: number): DatosProgreso {
  const ejercicio = listarEjercicios(bd).find((e) => e.id === ejercicioId);
  if (!ejercicio) throw new Error(`No existe el ejercicio con id ${ejercicioId}.`);
  const puntos = progreso1rm(sesionesDeEjercicio(bd, ejercicioId), ejercicio, historialPesoCorporal(bd));
  const e1rmPorFecha = new Map(puntos.map((p) => [p.fecha, p.e1rmKg]));
  return {
    ejercicio,
    sesiones: progresoDeEjercicio(bd, ejercicioId).map(({ fecha, pesoKg, repsTotal }) => ({
      fecha,
      pesoKg,
      repsTotal,
      e1rmKg: e1rmPorFecha.get(fecha) ?? null,
    })),
  };
}
