// Temporizador de descanso: la cuenta, como lógica pura (el reloj se pasa como argumento para poder probarla).
// Traducción del JavaScript de v1/temporizador.py.

/** Cuánto descansar si el modo no trae el dato (base vieja). */
export const SEGUNDOS_SI_FALTA = 90;
/** No avisar (vibrar) de un descanso que terminó hace más de esto: p. ej. al volver a abrir la app horas después. */
export const AVISO_MAXIMO_MS = 60_000;
/** Vibración al terminar: tres pulsos (sin sonido). */
export const PATRON_VIBRACION = [400, 150, 400, 150, 400];

export type EstadoDescanso = {
  fin: number; // momento en que termina (milisegundos, como Date.now())
  total: number; // segundos totales (para la barra)
  saltado: boolean;
  avisado: boolean; // ya vibró
};

export function iniciarDescanso(segundos: number | null, ahora: number): EstadoDescanso {
  const total = segundos && segundos > 0 ? segundos : SEGUNDOS_SI_FALTA;
  return { fin: ahora + total * 1000, total, saltado: false, avisado: false };
}

/** Segundos que faltan, redondeados hacia arriba (2,1 s se muestra como 0:03). Nunca negativo. */
export function restante(estado: EstadoDescanso, ahora: number): number {
  return Math.max(0, Math.ceil((estado.fin - ahora) / 1000));
}

/** Fracción completada (0 a 1), para la barra. */
export function avance(estado: EstadoDescanso, ahora: number): number {
  return Math.min(1, Math.max(0, 1 - restante(estado, ahora) / estado.total));
}

/** −30 s o +30 s. Restar no deja el fin en el pasado; sumar después de terminar vuelve a avisar. */
export function ajustar(estado: EstadoDescanso, segundos: number, ahora: number): EstadoDescanso {
  // Si ya había terminado, se suma desde ahora (+30 s = 30 s más), no desde cuando terminó.
  const fin = Math.max(ahora, Math.max(estado.fin, ahora) + segundos * 1000);
  return { ...estado, fin, total: Math.max(1, estado.total + segundos), avisado: fin > ahora ? false : estado.avisado };
}

/** true justo cuando hay que vibrar: terminó, no se avisó y no terminó hace rato. */
export function debeAvisar(estado: EstadoDescanso, ahora: number): boolean {
  return !estado.saltado && !estado.avisado && restante(estado, ahora) === 0 && ahora - estado.fin < AVISO_MAXIMO_MS;
}

/** 161 -> "2:41". */
export function formatoReloj(segundos: number): string {
  return `${Math.floor(segundos / 60)}:${String(segundos % 60).padStart(2, "0")}`;
}
