<!-- Pestaña Más: cómo mostrar los pesos y el respaldo. (Peso corporal e importar desde notas llegan después.) -->
<script lang="ts">
import type { BaseAbierta } from "../bd/cliente";
import { nombreArchivo } from "../bd/respaldo";
import { hoy } from "../logica/fechas";

let { abierta, persistente, alCambiar }: { abierta: BaseAbierta; persistente: boolean | null; alCambiar: () => void } =
  $props();

const OPCIONES_VISTA = ["Según el ejercicio", "kg", "lb"]; // los mismos textos que la v1 (se comparte el ajuste)
let vista = $state("Según el ejercicio");
let resumen = $state<{ ejercicios: number; series: number } | null>(null); // null mientras cuenta
let mensaje = $state("");

async function actualizar() {
  const [ejercicios, series, guardada] = await Promise.all([
    abierta.base.listarEjercicios(),
    abierta.base.contarSeries(),
    abierta.base.leerAjuste("vista_unidad", OPCIONES_VISTA[0] as string),
  ]);
  resumen = { ejercicios: ejercicios.length, series };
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

async function restaurar(evento: Event) {
  const archivo = (evento.currentTarget as HTMLInputElement).files?.[0];
  if (!archivo) return;
  try {
    await abierta.base.restaurarRespaldo(new Uint8Array(await archivo.arrayBuffer()));
    await actualizar();
    alCambiar();
    mensaje = "✅ Respaldo restaurado.";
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

  <section class="tarjeta" aria-label="Respaldo">
    <h2>Respaldo</h2>
    <p data-testid="resumen">{resumen ? `${resumen.ejercicios} ejercicios · ${resumen.series} series guardadas` : "Contando…"}</p>
    <button type="button" class="boton-principal" onclick={descargar}>⬇️ Descargar respaldo</button>
    <label class="boton-secundario archivo">
      ⬆️ Restaurar respaldo
      <input type="file" accept=".db,application/x-sqlite3,application/octet-stream" onchange={restaurar} hidden />
    </label>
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
</style>
