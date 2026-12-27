// Comparar nombres sin importar tildes, mayúsculas ni espacios. Traducción de partes de
// v1/nuevo_ejercicio.py (limpiar_nombre, clave) y v1/importar_notas.py (normalizar).

/** Quita tildes y cualquier letra fuera del alfabeto inglés: "búlgara" -> "bulgara", "ñ" -> "n". */
function sinTildes(texto: string): string {
  // NFKD separa "ú" en "u" + tilde; luego se borra todo lo que no es ASCII (la tilde suelta).
  // biome-ignore lint/suspicious/noControlCharactersInRegex: el rango ASCII completo es a propósito
  return texto.normalize("NFKD").replace(/[^\x00-\x7F]/g, "");
}

/** Sin espacios de más: "  Press   Arnold " -> "Press Arnold". */
export function limpiarNombre(nombre: string): string {
  return nombre.trim().split(/\s+/).filter(Boolean).join(" ");
}

/** Para comparar nombres: sin tildes, sin mayúsculas, sin espacios de más. */
export function clave(nombre: string): string {
  return sinTildes(limpiarNombre(nombre)).toLowerCase();
}

/** "Sentadilla Búlgara" -> "sentadillabulgara" (sin tildes, mayúsculas ni símbolos). */
export function normalizar(texto: string): string {
  return sinTildes(texto)
    .toLowerCase()
    .replace(/[^a-z0-9]/g, "");
}
