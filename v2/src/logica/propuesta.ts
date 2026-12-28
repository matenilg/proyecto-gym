// Proponer un ejercicio provisional: un link que abre un issue de GitHub ya escrito, con la línea lista para
// pegar en v1/configuracion.py. Traducción del resto de v1/nuevo_ejercicio.py.
import { EQUIPOS, type Equipo, GRUPOS, type Grupo } from "./equipo";
import { type Ejercicio, equipoDe } from "./nuevoEjercicio";
import { kgALb } from "./unidades";

export const REPOSITORIO = "https://github.com/matenilg/proyecto-gym";

const ID_YOUTUBE = "([A-Za-z0-9_-]{11})";
const FORMAS_YOUTUBE = [
  new RegExp(`youtube\\.com/watch\\?(?:.*&)?v=${ID_YOUTUBE}`),
  new RegExp(`youtu\\.be/${ID_YOUTUBE}`), // botón Compartir del teléfono
  new RegExp(`youtube\\.com/shorts/${ID_YOUTUBE}`),
];

/**
 * Cualquier link de YouTube -> formato estándar. Un link de búsqueda (los de la base grande) se acepta tal cual.
 * "" -> null (el video es opcional). Lanza un error si no es un link de YouTube.
 */
export function normalizarVideo(texto: string): string | null {
  const link = texto.trim();
  if (!link) return null;
  if (/^https:\/\/(www\.|m\.)?youtube\.com\/results\?search_query=\S+$/.test(link)) {
    return link.replace("://m.", "://www.").replace("://youtube.", "://www.youtube.");
  }
  for (const forma of FORMAS_YOUTUBE) {
    const id = forma.exec(link)?.[1];
    if (id) return `https://www.youtube.com/watch?v=${id}`;
  }
  throw new Error("El video debe ser un link de YouTube.");
}

/** Cómo se llama en configuracion.py el salto de cada equipo. */
const CONSTANTE: Record<Equipo, string> = {
  Barra: "INC_BARRA",
  Mancuernas: "INC_MANCUERNA",
  "Polea o máquina": "INC_POLEA_MAQUINA",
  "Peso corporal + lastre": "INC_LASTRE",
};

/** Lo que se propone: rango y salto con que parte el ejercicio (el grupo puede faltar en bases viejas). */
export type Propuesta = Omit<Ejercicio, "grupo"> & { grupo: Grupo | null; video: string | null };

/** Hasta 6 cifras y sin ceros de más, como el formato :g de Python. */
const corto = (n: number) => String(Number(n.toPrecision(6)));

/** El salto como se escribe en configuracion.py: la constante de SU equipo, o el valor ajustado. */
function saltoComoTexto(e: Propuesta): string {
  const equipo = equipoDe(e);
  if (Math.abs(EQUIPOS[equipo].incrementoKg - e.incrementoKg) < 1e-9) return CONSTANTE[equipo];
  return e.unidadIngreso === "lb" ? `lb_a_kg(${corto(kgALb(e.incrementoKg))})` : corto(e.incrementoKg);
}

// JSON.stringify deja un texto entre comillas que también es válido en Python: Press "A" -> "Press \"A\"".
const entreComillas = (texto: string) => JSON.stringify(texto);

/** El texto para pegar en EJERCICIOS de configuracion.py, con el mismo estilo del archivo. */
export function lineaConfiguracion(e: Propuesta): string {
  const extra = e.sumaPesoCorporal ? ',\n     "suma_peso_corporal": True' : "";
  return (
    `    {"nombre": ${entreComillas(e.nombre)}, "rep_min": ${e.repMin}, ` +
    `"rep_max": ${e.repMax}, "incremento_kg": ${saltoComoTexto(e)},\n` +
    `     "unidad_ingreso": "${e.unidadIngreso}", "mancuernas": ${e.mancuernas}, ` +
    `"tipo": "${e.tipo}", "grupo": "${e.grupo}"${extra}},`
  );
}

export function lineaVideo(nombre: string, video: string | null): string {
  return video ? `    ${entreComillas(nombre)}: ${entreComillas(video)},` : `    # (sin video para ${nombre})`;
}

/** Link que abre el issue ya escrito (sin claves: usa tu sesión de GitHub). */
export function urlPropuesta(e: Propuesta): string {
  const cuerpo = [
    "Propuesto desde la app.",
    "",
    `- Grupo: ${e.grupo ? GRUPOS[e.grupo] : "sin grupo"}`,
    `- Rango: ${e.repMin}–${e.repMax} reps · ${e.tipo}`,
    `- Video: ${e.video ?? "sin video"}`,
    "",
    "Para aceptarlo, en `configuracion.py`:",
    "",
    "En `EJERCICIOS`:",
    "```python",
    lineaConfiguracion(e),
    "```",
    "",
    "En `VIDEOS`:",
    "```python",
    lineaVideo(e.nombre, e.video),
    "```",
    "",
  ].join("\n");
  const titulo = `Nuevo ejercicio: ${e.nombre}`;
  return `${REPOSITORIO}/issues/new?title=${encodeURIComponent(titulo)}&body=${encodeURIComponent(cuerpo)}`;
}
