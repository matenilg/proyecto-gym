// La base grande de ejercicios (400). Traducción de la parte pura de v1/base_ejercicios.py;
// guardarla en la base de datos (cargarBase) va con la capa de datos (paso 4).
// Los datos vienen de v2/src/datos/base_ejercicios.json (v1/herramientas/exportar_a_v2.py).
import datosBase from "../datos/base_ejercicios.json";
import type { Equipo, Grupo, TipoEjercicio } from "./equipo";
import { armarEjercicio, type Ejercicio } from "./nuevoEjercicio";
import { clave } from "./textos";

export type EjercicioBase = {
  nombre: string;
  nombreEn: string;
  musculo: string;
  grupo: Grupo;
  tipo: TipoEjercicio;
  equipo: Equipo;
  mancuernas: number;
};

// El JSON se lee como texto genérico; aquí se declara su forma. base.test.ts verifica que cada
// ejercicio cumpla esos tipos de verdad (equipo, grupo y tipo válidos).
export const BASE = datosBase.base as EjercicioBase[];
export const VERSION: string = datosBase.version;

/** Rango de los ejercicios de la base: el mismo criterio de tus ejercicios. */
export const RANGO_SUGERIDO: Record<TipoEjercicio, [number, number]> = { compuesto: [6, 10], aislado: [10, 12] };

/** Como quote_plus de Python: espacios a "+" y también codifica !'()* (encodeURIComponent los deja). */
function codificarBusqueda(texto: string): string {
  return encodeURIComponent(texto)
    .replace(/[!'()*]/g, (c) => `%${c.charCodeAt(0).toString(16).toUpperCase()}`)
    .replace(/%20/g, "+");
}

/** Link de búsqueda en YouTube: siempre funciona, sin depender de un video puntual que pueda borrarse. */
export function videoDe(nombre: string): string {
  return `https://www.youtube.com/results?search_query=${codificarBusqueda(`${nombre} técnica`)}`;
}

/** La base sin los ejercicios que ya tienes (mismo nombre, sin importar tildes ni mayúsculas). */
export function disponibles<T extends { nombre: string }>(nombresExistentes: string[], base: T[]): T[] {
  const tuyos = new Set(nombresExistentes.map(clave));
  return base.filter((e) => !tuyos.has(clave(e.nombre)));
}

/** Un ejercicio de la base, con el mismo formato que los de configuración. */
export function comoEjercicio(e: EjercicioBase): Ejercicio {
  const [repMin, repMax] = RANGO_SUGERIDO[e.tipo];
  return armarEjercicio(e.nombre, e.grupo, e.tipo, e.equipo, e.mancuernas || 2, repMin, repMax);
}
