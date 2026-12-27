// Fechas para mostrar. Se guardan siempre completas ("2026-12-27"): el año nunca se pierde.
import { fechaYHoraLocal } from "./metricas";

/** "2026-12-27" -> "27/12/2026". */
export function fechaParaMostrar(fechaIso: string): string {
  const [anio, mes, dia] = fechaIso.split("-");
  return `${dia}/${mes}/${anio}`;
}

/** Fecha local de hoy, "AAAA-MM-DD". */
export function hoy(): string {
  return fechaYHoraLocal(new Date()).fecha;
}

/** Hora local de ahora, "HH:MM". */
export function horaActual(): string {
  return fechaYHoraLocal(new Date()).hora;
}
