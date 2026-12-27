// Lo que necesita cada pantalla, en una sola consulta (un solo viaje al worker).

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
  horasDeFecha,
  listarEjercicios,
  type ParametrosModo,
  parametrosDelModo,
  seriesDeSesion,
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
