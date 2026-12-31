<!-- Pestaña Más: cómo mostrar los pesos, peso corporal, importar notas, opciones de los ejercicios y respaldo. Las secciones grandes están en mas/. -->
<script lang="ts">
import type { EjercicioGuardado } from "../bd/bd";
import type { BaseAbierta } from "../bd/cliente";
import { leerBaseDeLaV1 } from "../bd/desdeV1";
import { nombreArchivo } from "../bd/respaldo";
import { fechaParaMostrar, hoy } from "../logica/fechas";
import AgregarEjercicio from "./mas/AgregarEjercicio.svelte";
import ImportarNotas from "./mas/ImportarNotas.svelte";
import OpcionesEjercicio from "./mas/OpcionesEjercicio.svelte";
import PesoCorporal from "./mas/PesoCorporal.svelte";

let { abierta, persistente, alCambiar }: { abierta: BaseAbierta; persistente: boolean | null; alCambiar: () => void } =
  $props();

const OPCIONES_VISTA = ["Según el ejercicio", "kg", "lb"]; // los mismos textos que la v1 (se comparte el ajuste)
let vista = $state("Según el ejercicio");
let ejercicios = $state.raw<EjercicioGuardado[]>([]); // una sola lista para todas las secciones
let series = $state<number | null>(null); // null mientras cuenta
let mensaje = $state("");
// Elegido, falta confirmar: un archivo o los datos de la v1. «que» lo describe y «listo» es el aviso al terminar.
let porRestaurar = $state.raw<{ que: string; listo: string; datos: Uint8Array } | null>(null);
let confirmado = $state(false);
let restauraciones = $state(0); // sube al restaurar: las secciones se vuelven a crear con los datos nuevos

async function actualizar() {
  const [lista, cantidad, guardada] = await Promise.all([
    abierta.base.listarEjercicios(),
    abierta.base.contarSeries(),
    abierta.base.leerAjuste("vista_unidad", OPCIONES_VISTA[0] as string),
  ]);
  ejercicios = lista;
  series = cantidad;
  vista = OPCIONES_VISTA.includes(guardada) ? guardada : (OPCIONES_VISTA[0] as string);
}
actualizar();

async function elegirVista(opcion: string) {
  vista = opcion;
  await abierta.base.guardarAjuste("vista_unidad", opcion);
  alCambiar();
}

async function descargar() {
  const datos = await abierta.base.exportarRespaldo();
  const enlace = document.createElement("a");
  enlace.href = URL.createObjectURL(new Blob([datos as BlobPart], { type: "application/x-sqlite3" }));
  enlace.download = nombreArchivo(hoy());
  enlace.click();
  URL.revokeObjectURL(enlace.href);
}

// Restaurar reemplaza todo: primero se revisa el archivo y después se pide confirmar.
async function elegirArchivo(evento: Event) {
  const campo = evento.currentTarget as HTMLInputElement;
  const archivo = campo.files?.[0];
  if (!archivo) return;
  cancelarRestaurar();
  const datos = new Uint8Array(await archivo.arrayBuffer());
  campo.value = ""; // para poder elegir el mismo archivo otra vez
  if (await abierta.base.esRespaldoValido(datos))
    porRestaurar = { que: `«${archivo.name}»`, listo: "✅ Respaldo restaurado.", datos };
  else mensaje = "❌ El archivo no es un respaldo válido de esta app.";
}

// Traer de la v1: la misma restauración, pero los bytes salen del almacenamiento de la v1 en este navegador.
async function buscarDatosDeLaV1() {
  cancelarRestaurar();
  const datos = await leerBaseDeLaV1().catch(() => null);
  const resumen = datos ? await abierta.base.resumirRespaldo(datos) : null;
  if (!datos || !resumen) {
    mensaje = "No encontré datos de la v1 en este navegador. Descarga un respaldo en la v1 y restáuralo aquí.";
    return;
  }
  const ultima = resumen.ultimaFecha ? `, la última del ${fechaParaMostrar(resumen.ultimaFecha)}` : "";
  porRestaurar = {
    que: `los datos de la v1 (${resumen.series} ${resumen.series === 1 ? "serie" : "series"}${ultima})`,
    listo: "✅ Datos de la v1 traídos.",
    datos,
  };
}

function cancelarRestaurar() {
  porRestaurar = null;
  confirmado = false;
  mensaje = "";
}

async function restaurar() {
  if (!porRestaurar || !confirmado) return;
  const { datos, listo } = porRestaurar;
  cancelarRestaurar();
  try {
    await abierta.base.restaurarRespaldo(datos);
    await actualizar();
    restauraciones++;
    alCambiar();
    mensaje = listo;
  } catch (e) {
    mensaje = `❌ ${e instanceof Error ? e.message : String(e)}`;
  }
}
</script>

<div class="pantalla">
  <section class="tarjeta" aria-label="Mostrar pesos en">
    <h2>Mostrar pesos en</h2>
    <div class="chips" role="radiogroup" aria-label="Mostrar pesos en">
      {#each OPCIONES_VISTA as opcion}
        <button type="button" role="radio" class="chip" aria-checked={vista === opcion} onclick={() => elegirVista(opcion)}>
          {opcion}
        </button>
      {/each}
    </div>
    <p class="tenue">Solo cambia cómo se muestran. Cada ejercicio se sigue ingresando en su propia unidad.</p>
  </section>

  {#key restauraciones}
    <PesoCorporal base={abierta.base} />
    <ImportarNotas base={abierta.base} {ejercicios} alCambiar={actualizar} />
    <OpcionesEjercicio base={abierta.base} {ejercicios} alCambiar={actualizar} />
    <AgregarEjercicio base={abierta.base} {ejercicios} alCambiar={actualizar} />
  {/key}

  <section class="tarjeta" aria-label="Respaldo">
    <h2>Respaldo</h2>
    <p data-testid="resumen">{series === null ? "Contando…" : `${ejercicios.length} ejercicios · ${series} series guardadas`}</p>
    <button type="button" class="boton-principal" onclick={descargar}>⬇️ Descargar respaldo</button>
    <label class="boton-secundario archivo">
      ⬆️ Restaurar respaldo
      <input type="file" accept=".db,application/x-sqlite3,application/octet-stream" onchange={elegirArchivo} hidden />
    </label>
    <button type="button" class="boton-secundario" onclick={buscarDatosDeLaV1}>📲 Traer datos de la v1</button>
    {#if porRestaurar}
      <div class="confirmar" role="group" aria-label="Confirmar restauración">
        <p>Vas a restaurar {porRestaurar.que}.</p>
        <label><input type="checkbox" bind:checked={confirmado} /> Entiendo que reemplaza mis datos actuales</label>
        <div class="chips">
          <button type="button" class="boton-secundario" onclick={cancelarRestaurar}>Cancelar</button>
          <button type="button" class="boton-secundario" disabled={!confirmado} onclick={restaurar}>Restaurar</button>
        </div>
      </div>
    {/if}
    {#if mensaje}<p role="status">{mensaje}</p>{/if}
    <p class="tenue">
      SQLite {abierta.estado.versionSqlite} ·
      {persistente ? "almacenamiento persistente" : "el navegador podría borrar los datos si falta espacio: descarga respaldos"}
    </p>
  </section>
</div>

<style>
  .pantalla { display: flex; flex-direction: column; gap: 0.85rem; }
  h2 { font-size: 1.05rem; margin-bottom: 0.6rem; }
  .archivo { display: block; margin-top: 0.5rem; text-align: center; cursor: pointer; }
  .confirmar { margin-top: 0.75rem; padding: 0.75rem; border: 1px solid var(--lava); border-radius: 0.6rem; }
  .confirmar p { margin: 0 0 0.5rem; }
  .confirmar label { display: block; margin-bottom: 0.75rem; }
</style>
