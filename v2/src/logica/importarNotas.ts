// Importar entrenamientos copiados desde la app de notas del celular. Traducción de la parte pura
// de v1/importar_notas.py (leer el texto); guardarlo (importar) va con la capa de datos (paso 4).
//
// Formato (una fecha y debajo los ejercicios de ese día):
//
//     22/12
//     Banca 60x10, 60x9, 60x8@1
//     Pullover 40x12
//     Remo 60x10x3          <- "x3" al final = 3 series iguales
//
// - Serie: peso x repeticiones, con RIR opcional (@2). Sin RIR se asume RIR_POR_DEFECTO.
// - El peso va en la unidad del ejercicio; se puede forzar con "kg" o "lb" (20kg x12).
// - El nombre puede ser corto y sin tildes: "banca", "bulgara", "pull up".
import { type Serie, serie } from "./progresion";
import { normalizar } from "./textos";
import { aKg, type Unidad } from "./unidades";

export const RIR_POR_DEFECTO = 2;

const FECHA = /^\s*(\d{1,2})[/-](\d{1,2})(?:[/-](\d{2}|\d{4}))?\s*:?\s*$/;
// peso [unidad] x reps, @RIR (opcional), x3 = cantidad de series (opcional). "g" = buscar todas; "i" = sin mayúsculas.
const SERIE = /(\d+(?:[.,]\d+)?)\s*(kg|lb)?\s*[x×]\s*(\d+)(?:\s*@\s*(\d+)\+?)?(?:\s*[x×]\s*(\d+))?/gi;

/** Lo mínimo que necesita el importador de cada ejercicio. */
export type EjercicioImportable = { id: number; nombre: string; unidadIngreso: Unidad; deBase?: boolean };

export type Registro = {
  fecha: string; // "AAAA-MM-DD"
  ejercicioId: number;
  nombre: string;
  series: Serie[];
  rirAsumido: boolean; // true si alguna serie no traía RIR
};

export type ErrorLinea = { numeroLinea: number; texto: string; mensaje: string };

/** El ejercicio cuyo nombre contiene al de la nota, o un mensaje de error. */
export function buscarEjercicio<T extends EjercicioImportable>(
  nombre: string,
  ejercicios: T[],
): { ejercicio: T | null; mensaje: string } {
  const buscado = normalizar(nombre);
  const exacto = ejercicios.find((e) => normalizar(e.nombre) === buscado);
  if (exacto) return { ejercicio: exacto, mensaje: "" };
  let candidatos = ejercicios.filter((e) => buscado && normalizar(e.nombre).includes(buscado));
  if (candidatos.length === 1) return { ejercicio: candidatos[0] as T, mensaje: "" };
  // Con la base grande, «banca» calza con muchos: si solo uno es TUYO (no de la base), es ese.
  const tuyos = candidatos.filter((e) => !e.deBase);
  if (tuyos.length === 1) return { ejercicio: tuyos[0] as T, mensaje: "" };
  if (tuyos.length > 0) candidatos = tuyos;
  if (candidatos.length === 0) return { ejercicio: null, mensaje: `No reconozco el ejercicio '${nombre}'.` };
  const nombres =
    candidatos
      .slice(0, 5)
      .map((e) => e.nombre)
      .join(", ") + (candidatos.length > 5 ? ", …" : "");
  return { ejercicio: null, mensaje: `'${nombre}' calza con varios ejercicios (${nombres}). Escribe más del nombre.` };
}

const dosDigitos = (n: number) => String(n).padStart(2, "0");

/** true si la fecha existe en el calendario (31/02 no existe). */
function existe(anio: number, mes: number, dia: number): boolean {
  const fecha = new Date(Date.UTC(anio, mes - 1, dia));
  return fecha.getUTCFullYear() === anio && fecha.getUTCMonth() === mes - 1 && fecha.getUTCDate() === dia;
}

/**
 * "22/12" -> "2026-12-22" (con hoy = "2026-12-26"). null si la línea no es una fecha.
 * Lanza un error si parece fecha pero no existe (31/02).
 */
export function leerFecha(linea: string, hoy: string): string | null {
  const partes = FECHA.exec(linea);
  if (!partes) return null;
  const dia = Number(partes[1]);
  const mes = Number(partes[2]);
  const anioTexto = partes[3];
  let anio: number;
  if (anioTexto === undefined) {
    anio = Number(hoy.slice(0, 4));
    // Una fecha "futura" sin año es del año pasado. Las fechas ISO se comparan bien como texto.
    if (`${anio}-${dosDigitos(mes)}-${dosDigitos(dia)}` > hoy) anio -= 1;
  } else {
    anio = Number(anioTexto);
    if (anio < 100) anio += 2000;
  }
  if (!existe(anio, mes, dia)) throw new Error("Fecha inválida.");
  return `${anio}-${dosDigitos(mes)}-${dosDigitos(dia)}`;
}

/** Lee el texto pegado. No guarda nada: devuelve lo que entendió y lo que no. */
export function interpretar(
  texto: string,
  ejercicios: EjercicioImportable[],
  hoy: string,
): { registros: Registro[]; errores: ErrorLinea[] } {
  const registros: Registro[] = [];
  const errores: ErrorLinea[] = [];
  let fechaActual: string | null = null;

  texto.split(/\r?\n/).forEach((linea, indice) => {
    const numeroLinea = indice + 1;
    const error = (mensaje: string) => errores.push({ numeroLinea, texto: linea, mensaje });
    if (!linea.trim()) return;

    let fecha: string | null;
    try {
      fecha = leerFecha(linea, hoy);
    } catch {
      error("Fecha inválida.");
      return;
    }
    if (fecha !== null) {
      fechaActual = fecha;
      return;
    }

    const encontradas = [...linea.matchAll(SERIE)];
    const primera = encontradas[0];
    if (primera === undefined) {
      error("No encontré series (formato: peso x reps, ej. 60x10).");
      return;
    }
    if (fechaActual === null) {
      error("Falta una línea con la fecha antes (ej. 22/12).");
      return;
    }

    const nombre = linea.slice(0, primera.index).replace(/^[ :\-\t]+|[ :\-\t]+$/g, "");
    const { ejercicio, mensaje } = buscarEjercicio(nombre, ejercicios);
    if (ejercicio === null) {
      error(mensaje || "Falta el nombre del ejercicio.");
      return;
    }

    const series: Serie[] = [];
    let rirAsumido = false;
    for (const [, peso = "0", unidad, reps = "0", rir, veces] of encontradas) {
      const pesoKg = aKg(Number(peso.replace(",", ".")), (unidad?.toLowerCase() as Unidad) ?? ejercicio.unidadIngreso);
      if (rir === undefined) rirAsumido = true;
      const s = serie(pesoKg, Number(reps), rir === undefined ? RIR_POR_DEFECTO : Number(rir));
      for (let i = 0; i < (veces === undefined ? 1 : Number(veces)); i++) series.push({ ...s });
    }

    registros.push({ fecha: fechaActual, ejercicioId: ejercicio.id, nombre: ejercicio.nombre, series, rirAsumido });
  });
  return { registros, errores };
}
