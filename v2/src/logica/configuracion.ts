// Tu configuración: modos, tus ejercicios (con video) y grupos por tipo de día.
// Los datos vienen de v2/src/datos/configuracion.json, exportado desde v1/configuracion.py
// (la fuente de verdad mientras exista la v1). Cargarlos en la base de datos va en el paso 4.
import datos from "../datos/configuracion.json";
import type { Grupo } from "./equipo";
import type { Ejercicio } from "./nuevoEjercicio";
import { clave } from "./textos";

export type Modo = {
  nombre: string;
  repMin: number;
  repMax: number;
  rirMin: number;
  rirMax: number;
  descansoCompuesto: string;
  descansoAislado: string;
  descansoCompuestoSeg: number;
  descansoAisladoSeg: number;
  fuente: string;
};

export type EjercicioConfigurado = Ejercicio & { video: string | null };

// Forma declarada del JSON; configuracion.test.ts verifica que se cumpla.
export const MODOS = datos.modos as Modo[];
export const EJERCICIOS = datos.ejercicios as EjercicioConfigurado[];
/** Ejercicios que cambiaron de nombre (viejo -> nuevo): al abrir se renombra el guardado en vez de crear otro. */
export const RENOMBRADOS = datos.renombrados as Record<string, string>;
export const GRUPOS_POR_DIA = datos.gruposPorDia as Record<string, Grupo[] | null>; // null = todos

/** Los ejercicios que corresponden a ese tipo de día, en orden alfabético (sin importar tildes). */
export function filtrarEjercicios<T extends { nombre: string; grupo: string | null }>(
  ejercicios: T[],
  tipoDia: string,
): T[] {
  const grupos = GRUPOS_POR_DIA[tipoDia] ?? null;
  const visibles = ejercicios.filter((e) => grupos === null || (e.grupo !== null && grupos.includes(e.grupo as Grupo)));
  // Comparación simple de texto, como sorted() de Python (localeCompare usa reglas del idioma y podría ordenar distinto).
  return visibles.sort((a, b) => (clave(a.nombre) < clave(b.nombre) ? -1 : clave(a.nombre) > clave(b.nombre) ? 1 : 0));
}
