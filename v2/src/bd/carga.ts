// Cargas en la base: tu configuración, la base grande de ejercicios y lo importado desde las notas.
// Traducción de cargar_configuracion (v1/configuracion.py), cargar_base (v1/base_ejercicios.py) e
// importar (v1/importar_notas.py). Se usa savepoint (una transacción que se puede anidar): todo se
// guarda junto al final, o nada si algo falla, y es mucho más rápido que guardar fila por fila.
import { BASE, comoEjercicio, disponibles, type EjercicioBase, VERSION, videoDe } from "../logica/baseEjercicios";
import { EJERCICIOS, type EjercicioConfigurado, MODOS, type Modo, RENOMBRADOS } from "../logica/configuracion";
import type { Registro } from "../logica/importarNotas";
import {
  type BD,
  borrarEjerciciosDeBase,
  buscarSesion,
  crearTablas,
  guardarAjuste,
  guardarEjercicio,
  guardarModo,
  idDelModo,
  leerAjuste,
  listarEjercicios,
  registrarSerie,
  renombrarEjercicios,
  seriesDeSesion,
  sesionDeFecha,
} from "./bd";

/**
 * Agrega los ejercicios de la base que aún no están. Devuelve cuántos agregó.
 * Solo trabaja si la versión de la base cambió (se anota en `ajustes`): así no reescribe cientos de
 * ejercicios cada vez que se abre la app. Nunca toca los que ya existen (tus ajustes se respetan).
 */
export function cargarBase(bd: BD, modoId: number, base: EjercicioBase[] = BASE, version: string = VERSION): number {
  if (leerAjuste(bd, "version_base", "") === version) return 0;
  let nuevos: EjercicioBase[] = [];
  bd.savepoint(() => {
    // Lo que salió de la base se borra con sus series (decisión del usuario); lo que sigue no se toca.
    borrarEjerciciosDeBase(
      bd,
      base.map((e) => e.nombre),
    );
    nuevos = disponibles(
      listarEjercicios(bd).map((e) => e.nombre),
      base,
    );
    for (const e of nuevos) {
      guardarEjercicio(bd, { ...comoEjercicio(e), modoId, video: videoDe(e.nombre), deBase: true });
    }
    guardarAjuste(bd, "version_base", version);
  });
  return nuevos.length;
}

/** Crea las tablas y carga (o actualiza) los modos, tus ejercicios y la base grande. Se llama al abrir la app. */
export function cargarConfiguracion(
  bd: BD,
  config: { modos: Modo[]; ejercicios: EjercicioConfigurado[]; renombrados?: Record<string, string> } = {
    modos: MODOS,
    ejercicios: EJERCICIOS,
    renombrados: RENOMBRADOS,
  },
): void {
  crearTablas(bd);
  bd.savepoint(() => {
    for (const modo of config.modos) guardarModo(bd, modo);
    const modoId = idDelModo(bd, "hipertrofia"); // los ejercicios parten en hipertrofia
    if (modoId === null) throw new Error("Falta el modo hipertrofia en la configuración.");
    renombrarEjercicios(bd, config.renombrados ?? {}); // antes de cargar: si no, el nombre nuevo crearía otro
    for (const e of config.ejercicios) guardarEjercicio(bd, { ...e, modoId });
    cargarBase(bd, modoId);
  });
}

/** Guarda lo leído de las notas. Si ese ejercicio ya tiene series ese día, lo salta (no duplica). */
export function importar(bd: BD, registros: Registro[]): { importados: number; omitidos: number } {
  let importados = 0;
  let omitidos = 0;
  bd.savepoint(() => {
    for (const r of registros) {
      const existente = buscarSesion(bd, r.fecha);
      if (existente !== null && seriesDeSesion(bd, existente, r.ejercicioId).length > 0) {
        omitidos++;
        continue;
      }
      const sesionId = sesionDeFecha(bd, r.fecha);
      for (const s of r.series) registrarSerie(bd, sesionId, r.ejercicioId, s.pesoKg, s.repeticiones, s.rir);
      importados++;
    }
  });
  return { importados, omitidos };
}
