// Armar y validar un ejercicio, con el mismo formato que los de configuración.
// Traducción de la parte de v1/nuevo_ejercicio.py que usa la base de ejercicios. El resto
// (proponer por GitHub) se traduce con las pantallas.
import { EQUIPOS, type Equipo, GRUPOS, type Grupo, type TipoEjercicio } from "./equipo";
import { clave, limpiarNombre } from "./textos";
import type { Unidad } from "./unidades";

/** Un ejercicio con el formato de v2/src/datos/configuracion.json. */
export type Ejercicio = {
  nombre: string;
  repMin: number;
  repMax: number;
  incrementoKg: number;
  unidadIngreso: Unidad;
  mancuernas: number; // 0 = barra, polea, máquina o peso corporal; 1 = una mancuerna; 2 = dos
  tipo: TipoEjercicio;
  grupo: Grupo;
  sumaPesoCorporal: boolean;
};

export function armarEjercicio(
  nombre: string,
  grupo: Grupo,
  tipo: TipoEjercicio,
  equipo: Equipo,
  mancuernas: number,
  repMin: number,
  repMax: number,
): Ejercicio {
  const datos = EQUIPOS[equipo];
  return {
    nombre: limpiarNombre(nombre),
    repMin,
    repMax,
    incrementoKg: datos.incrementoKg,
    unidadIngreso: datos.unidadIngreso,
    mancuernas: equipo === "Mancuernas" ? mancuernas : 0,
    tipo,
    grupo,
    sumaPesoCorporal: datos.sumaPesoCorporal,
  };
}

/** Lista de errores; vacía si se puede guardar. */
export function validar(ejercicio: Ejercicio, nombresExistentes: string[], rangoModo: [number, number]): string[] {
  const errores: string[] = [];
  if (ejercicio.nombre.length < 3) {
    errores.push("Escribe el nombre del ejercicio (mínimo 3 letras).");
  } else {
    const parecido = nombresExistentes.find((n) => clave(n) === clave(ejercicio.nombre));
    if (parecido) errores.push(`Ya existe «${parecido}».`);
  }
  const [modoMin, modoMax] = rangoModo;
  if (!(modoMin <= ejercicio.repMin && ejercicio.repMin <= ejercicio.repMax && ejercicio.repMax <= modoMax)) {
    errores.push(`El rango debe ir de menor a mayor y quedar dentro de ${modoMin}–${modoMax} reps.`);
  }
  if (!(ejercicio.grupo in GRUPOS)) errores.push("Elige un grupo.");
  return errores;
}

/** El equipo, deducido de cómo se registra el ejercicio. */
export function equipoDe(ejercicio: Pick<Ejercicio, "sumaPesoCorporal" | "mancuernas" | "unidadIngreso">): Equipo {
  if (ejercicio.sumaPesoCorporal) return "Peso corporal + lastre";
  if (ejercicio.mancuernas > 0) return "Mancuernas";
  return ejercicio.unidadIngreso === "lb" ? "Polea o máquina" : "Barra";
}
