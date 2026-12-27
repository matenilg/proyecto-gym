// Conversión kg <-> lb. Todo se guarda en kg; lb solo al ingresar o mostrar.
// Traducción de unidades.py (v1).

export type Unidad = "kg" | "lb";

export const KG_POR_LB = 0.45359237; // valor exacto, por definición internacional

/**
 * Redondea como round() de Python: los empates van al número PAR (2.5 -> 2, 3.5 -> 4).
 * Math.round de JavaScript siempre sube los empates (2.5 -> 3): usarlo daría números
 * distintos a los de la v1 en los casos límite.
 */
export function redondear(valor: number, decimales = 0): number {
  const factor = 10 ** decimales;
  const escalado = valor * factor;
  const abajo = Math.floor(escalado);
  const diferencia = escalado - abajo;
  let entero: number;
  if (diferencia > 0.5) entero = abajo + 1;
  else if (diferencia < 0.5) entero = abajo;
  else entero = abajo % 2 === 0 ? abajo : abajo + 1; // empate exacto: al par
  return entero / factor;
}

export function lbAKg(lb: number): number {
  return lb * KG_POR_LB;
}

export function kgALb(kg: number): number {
  return kg / KG_POR_LB;
}

/** Peso guardado (kg) -> número para mostrar en la unidad pedida, redondeado. */
export function desdeKg(kg: number, unidad: Unidad): number {
  return unidad === "lb" ? redondear(kgALb(kg), 1) : redondear(kg, 2);
}

/** Número ingresado en la unidad pedida -> kg para guardar. */
export function aKg(valor: number, unidad: Unidad): number {
  return unidad === "lb" ? lbAKg(valor) : valor;
}

/** 60, "kg" -> "60 kg"; 6.8039, "lb" -> "15 lb"; 62.5, "kg" -> "62,5 kg". */
export function formatearPeso(kg: number, unidad: Unidad): string {
  // String() de un número ya redondeado no deja ceros de más (como el formato :g de Python).
  return `${String(desdeKg(kg, unidad)).replace(".", ",")} ${unidad}`;
}
