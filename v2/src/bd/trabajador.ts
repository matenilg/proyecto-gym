// El worker de la base de datos: corre en un hilo aparte del navegador (OPFS solo existe en workers).
// Guarda la base como archivo en el almacenamiento privado del navegador (OPFS), con el VFS
// "opfs-sahpool" de SQLite: no necesita encabezados especiales del servidor (funciona en GitHub Pages).
// Cada cambio queda guardado al instante.
//
// La pantalla le manda mensajes { id, nombre, args } (ver cliente.ts) y el worker responde con el resultado.
import sqlite3InitModule, { type OpfsSAHPoolDatabase, type SAHPoolUtil } from "@sqlite.org/sqlite-wasm";
import * as bd from "./bd";
import * as carga from "./carga";
import * as consultas from "./consultas";
import { esRespaldoValido, type ResumenRespaldo, resumirRespaldo } from "./respaldo";

const ARCHIVO = "/fornnido.db";
const ANTES_DE_RESTAURAR = "/fornnido.antes_de_restaurar.db";

// Las funciones de bd.ts y carga.ts que la pantalla puede usar. Reciben la base como primer argumento;
// el worker se la pasa, así la pantalla no la ve nunca.
const conBase = {
  listarEjercicios: bd.listarEjercicios,
  listarModos: bd.listarModos,
  idDeEjercicio: bd.idDeEjercicio,
  configDeEjercicio: bd.configDeEjercicio,
  parametrosDelModo: bd.parametrosDelModo,
  historialDeEjercicio: bd.historialDeEjercicio,
  ultimaSesion: bd.ultimaSesion,
  ultimaSerie: bd.ultimaSerie,
  sesionesDeEjercicio: bd.sesionesDeEjercicio,
  progresoDeEjercicio: bd.progresoDeEjercicio,
  buscarSesion: bd.buscarSesion,
  sesionDeFecha: bd.sesionDeFecha,
  seriesDeSesion: bd.seriesDeSesion,
  registrarSerie: bd.registrarSerie,
  borrarSerie: bd.borrarSerie,
  horasDeFecha: bd.horasDeFecha,
  guardarPesoCorporal: bd.guardarPesoCorporal,
  borrarPesoCorporal: bd.borrarPesoCorporal,
  historialPesoCorporal: bd.historialPesoCorporal,
  cambiarUnidad: bd.cambiarUnidad,
  cambiarIncremento: bd.cambiarIncremento,
  cambiarModo: bd.cambiarModo,
  leerAjuste: bd.leerAjuste,
  guardarAjuste: bd.guardarAjuste,
  idDelModo: bd.idDelModo,
  rangoDelModo: bd.rangoDelModo,
  guardarEjercicio: bd.guardarEjercicio,
  borrarEjercicioProvisional: bd.borrarEjercicioProvisional,
  importarNotas: carga.importar,
  datosParaRegistrar: consultas.datosParaRegistrar,
  datosParaProgreso: consultas.datosParaProgreso,
  contarSeries: (base: bd.BD) => Number(base.selectValue("SELECT COUNT(*) FROM series")),
};

/** La función sin su primer argumento (la base): así la ve la pantalla. */
type SinBase<F> = F extends (base: bd.BD, ...args: infer A) => infer R ? (...args: A) => R : never;

export type Estado = { versionSqlite: string; archivo: string };

export type Api = { [K in keyof typeof conBase]: SinBase<(typeof conBase)[K]> } & {
  estado: () => Estado;
  esRespaldoValido: (datos: Uint8Array) => boolean;
  resumirRespaldo: (datos: Uint8Array) => ResumenRespaldo | null;
  exportarRespaldo: () => Uint8Array;
  restaurarRespaldo: (datos: Uint8Array) => Promise<void>;
};

export type Pedido = { id: number; nombre: keyof Api; args: unknown[] };
export type Respuesta = { id: number; ok: true; resultado: unknown } | { id: number; ok: false; error: string };
/** El primer mensaje del worker: listo para usarse, o por qué no pudo abrir la base. */
export type Aviso = { listo: true; estado: Estado } | { listo: false; error: string };

const sqlite3 = await sqlite3InitModule();

function abrir(pool: SAHPoolUtil): OpfsSAHPoolDatabase {
  const base = new pool.OpfsSAHPoolDb(ARCHIVO);
  bd.prepararConexion(base);
  carga.cargarConfiguracion(base); // crea o migra las tablas y carga tu configuración (como la v1 al abrir)
  return base;
}

async function iniciar(): Promise<Api> {
  // Falla si la app ya está abierta en otra pestaña: este VFS admite un solo usuario a la vez.
  const pool = await sqlite3.installOpfsSAHPoolVfs({ name: "fornnido" });
  let base = abrir(pool);

  const api = Object.fromEntries(
    Object.entries(conBase).map(([nombre, funcion]) => [
      nombre,
      (...args: unknown[]) => (funcion as (b: bd.BD, ...a: unknown[]) => unknown)(base, ...args),
    ]),
  ) as Api;

  api.estado = () => ({ versionSqlite: sqlite3.version.libVersion, archivo: ARCHIVO });
  api.esRespaldoValido = (datos: Uint8Array) => esRespaldoValido(sqlite3, datos); // antes de pedir confirmación
  api.resumirRespaldo = (datos: Uint8Array) => resumirRespaldo(sqlite3, datos); // qué trae, antes de confirmar
  api.exportarRespaldo = () => pool.exportFile(ARCHIVO);
  api.restaurarRespaldo = async (datos: Uint8Array) => {
    if (!esRespaldoValido(sqlite3, datos)) throw new Error("El archivo no es un respaldo válido de esta app.");
    const actual = pool.exportFile(ARCHIVO);
    base.close();
    await pool.importDb(ANTES_DE_RESTAURAR, actual); // copia de seguridad de lo que había (como la v1)
    await pool.importDb(ARCHIVO, datos);
    base = abrir(pool); // migra un respaldo viejo y carga la configuración
  };
  return api;
}

iniciar().then(
  (api) => {
    self.onmessage = async ({ data }: MessageEvent<Pedido>) => {
      try {
        const funcion = api[data.nombre] as (...a: unknown[]) => unknown;
        const resultado = await funcion(...data.args);
        self.postMessage({ id: data.id, ok: true, resultado } satisfies Respuesta);
      } catch (e) {
        self.postMessage({
          id: data.id,
          ok: false,
          error: e instanceof Error ? e.message : String(e),
        } satisfies Respuesta);
      }
    };
    self.postMessage({ listo: true, estado: api.estado() } satisfies Aviso);
  },
  (e: unknown) => {
    const texto = e instanceof Error ? e.message : String(e);
    self.postMessage({ listo: false, error: texto } satisfies Aviso);
  },
);
