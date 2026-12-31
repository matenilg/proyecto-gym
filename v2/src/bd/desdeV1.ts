// Traer los datos de la v1 sin pasar por un archivo.
// La v1 corre con stlite, que guarda su carpeta /mnt en IndexedDB (con el sistema de archivos IDBFS de
// Emscripten): una base llamada "/mnt", con el almacén "FILE_DATA" y una entrada por archivo, cuya clave
// es la ruta y cuyo valor es { timestamp, mode, contents }. contents son los bytes de gym.db.
// IndexedDB se separa por dominio, no por carpeta: la v2 (en /v2/) ve la de la v1.
// Comprobado con la v1 publicada (stlite 0.x); la v1 ya no cambia, así que este formato tampoco.

export const BASE_IDB = "/mnt";
export const ALMACEN = "FILE_DATA";
export const RUTA_V1 = "/mnt/gym.db";

/** Los bytes de la base de la v1 en este navegador, o null si la v1 nunca guardó datos aquí. */
export async function leerBaseDeLaV1(fabrica: IDBFactory = indexedDB): Promise<Uint8Array | null> {
  // indexedDB.open() crea la base si no existe: primero se mira la lista, para no dejar una vacía.
  const bases = await fabrica.databases();
  if (!bases.some((b) => b.name === BASE_IDB)) return null;

  const bd = await new Promise<IDBDatabase>((resolver, rechazar) => {
    const pedido = fabrica.open(BASE_IDB);
    pedido.onsuccess = () => resolver(pedido.result);
    pedido.onerror = () => rechazar(pedido.error);
  });
  try {
    if (!bd.objectStoreNames.contains(ALMACEN)) return null;
    const entrada = await new Promise<unknown>((resolver, rechazar) => {
      const pedido = bd.transaction(ALMACEN, "readonly").objectStore(ALMACEN).get(RUTA_V1);
      pedido.onsuccess = () => resolver(pedido.result);
      pedido.onerror = () => rechazar(pedido.error);
    });
    const contenido = (entrada as { contents?: unknown } | undefined)?.contents;
    return contenido instanceof Uint8Array ? contenido : null;
  } finally {
    bd.close(); // si quedara abierta, la v1 no podría actualizar su base
  }
}
