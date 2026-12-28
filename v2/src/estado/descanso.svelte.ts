// El descanso en curso, compartido por toda la app (Registrar lo inicia, el temporizador lo muestra).
// Se guarda en el teléfono (localStorage): recargar o cambiar de pestaña no reinicia la cuenta.
// Archivo .svelte.ts: permite usar $state fuera de un componente.
import { SvelteSet } from "svelte/reactivity";
import { ajustar, type EstadoDescanso, iniciarDescanso } from "../logica/descanso";

// Distinta de la v1 ("fornnido_descanso"): las dos versiones comparten el almacenamiento del sitio.
const CLAVE = "fornnido_v2_descanso";

function leer(): EstadoDescanso | null {
  try {
    return JSON.parse(localStorage.getItem(CLAVE) ?? "null");
  } catch {
    return null;
  }
}

export const descanso = $state<{ actual: EstadoDescanso | null }>({ actual: leer() });

function guardar(estado: EstadoDescanso | null) {
  descanso.actual = estado;
  if (estado) localStorage.setItem(CLAVE, JSON.stringify(estado));
  else localStorage.removeItem(CLAVE);
}

/** Parte una cuenta nueva (al guardar una serie o terminar una de calentamiento). */
export const empezarDescanso = (segundos: number | null) => guardar(iniciarDescanso(segundos, Date.now()));
export const ajustarDescanso = (segundos: number) => {
  if (descanso.actual) guardar(ajustar(descanso.actual, segundos, Date.now()));
};
export const saltarDescanso = () => guardar(null);
export const marcarAvisado = () => {
  if (descanso.actual) guardar({ ...descanso.actual, avisado: true });
};

/**
 * Series de calentamiento ya hechas ("fecha|ejercicio|índice"). Solo en memoria, como en la v1:
 * no se registran ni cuentan para la progresión.
 */
export const calentamientoHecho = new SvelteSet<string>();
