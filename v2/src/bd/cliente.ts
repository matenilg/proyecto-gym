// Lo que usan las pantallas para hablar con la base: cada función devuelve una promesa (await).
// Por dentro manda un mensaje al worker (trabajador.ts) y espera su respuesta.
//
//   const base = await abrirBase();
//   const ejercicios = await base.listarEjercicios();
import type { Api, Aviso, Estado, Pedido, Respuesta } from "./trabajador";

/** Cada función de la Api, pero asíncrona (el resultado llega por mensaje). */
export type BaseRemota = { [K in keyof Api]: (...args: Parameters<Api[K]>) => Promise<Awaited<ReturnType<Api[K]>>> };

export type BaseAbierta = { base: BaseRemota; estado: Estado };

/** Inicia el worker y espera a que la base esté lista. Falla con un mensaje claro si no se puede abrir. */
export function abrirBase(): Promise<BaseAbierta> {
  const worker = new Worker(new URL("./trabajador.ts", import.meta.url), { type: "module" });
  const pendientes = new Map<number, { resolver: (v: unknown) => void; rechazar: (e: Error) => void }>();
  let siguienteId = 1;

  const base = new Proxy({} as BaseRemota, {
    get:
      (_, nombre) =>
      (...args: unknown[]) =>
        new Promise((resolver, rechazar) => {
          const id = siguienteId++;
          pendientes.set(id, { resolver, rechazar });
          worker.postMessage({ id, nombre: nombre as keyof Api, args } satisfies Pedido);
        }),
  });

  return new Promise((resolver, rechazar) => {
    worker.onmessage = ({ data }: MessageEvent<Aviso | Respuesta>) => {
      if ("listo" in data) {
        if (data.listo) resolver({ base, estado: data.estado });
        else rechazar(new Error(explicar(data.error)));
        return;
      }
      const pendiente = pendientes.get(data.id);
      pendientes.delete(data.id);
      if (data.ok) pendiente?.resolver(data.resultado);
      else pendiente?.rechazar(new Error(data.error));
    };
    worker.onerror = (e) => rechazar(new Error(`No se pudo iniciar la base: ${e.message}`));
  });
}

function explicar(error: string): string {
  if (/access handle|NoModificationAllowed|locked/i.test(error)) {
    return "Fornnido ya está abierta en otra pestaña o ventana. Ciérrala y vuelve a cargar esta.";
  }
  return `No se pudo abrir la base de datos: ${error}`;
}

/** Pide al navegador no borrar los datos de la app si el teléfono se queda sin espacio. */
export async function pedirAlmacenamientoPersistente(): Promise<boolean> {
  return (await navigator.storage?.persist?.()) ?? false;
}
