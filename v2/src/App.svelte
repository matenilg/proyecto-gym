<!-- Pantalla principal de la v2. Por ahora (paso 4): estado de la base de datos y respaldo.
     Las pantallas de registro llegan en el paso 5. No escribe datos de prueba: aquí pueden estar tus datos reales. -->
<script lang="ts">
import { useRegisterSW } from "virtual:pwa-register/svelte";
import { abrirBase, type BaseAbierta, pedirAlmacenamientoPersistente } from "./bd/cliente";
import { nombreArchivo } from "./bd/respaldo";
import { fechaYHoraLocal } from "./logica/metricas";

const { needRefresh: hayVersionNueva, updateServiceWorker } = useRegisterSW();

// $state.raw: la conexión se guarda tal cual ($state la envolvería y escondería las funciones del worker).
let abierta: BaseAbierta | null = $state.raw(null);
let error = $state("");
let persistente: boolean | null = $state(null);
let resumen = $state({ ejercicios: 0, series: 0 });
let mensaje = $state("");

async function actualizarResumen() {
  if (!abierta) return;
  const [ejercicios, series] = await Promise.all([abierta.base.listarEjercicios(), abierta.base.contarSeries()]);
  resumen = { ejercicios: ejercicios.length, series };
}

async function iniciar() {
  try {
    persistente = await pedirAlmacenamientoPersistente();
    abierta = await abrirBase();
    await actualizarResumen();
  } catch (e) {
    error = e instanceof Error ? e.message : String(e);
  }
}

async function descargar() {
  if (!abierta) return;
  const datos = await abierta.base.exportarRespaldo();
  const enlace = document.createElement("a");
  enlace.href = URL.createObjectURL(new Blob([datos as BlobPart], { type: "application/x-sqlite3" }));
  enlace.download = nombreArchivo(fechaYHoraLocal(new Date()).fecha);
  enlace.click();
  URL.revokeObjectURL(enlace.href);
}

async function restaurar(evento: Event) {
  const archivo = (evento.currentTarget as HTMLInputElement).files?.[0];
  if (!abierta || !archivo) return;
  try {
    await abierta.base.restaurarRespaldo(new Uint8Array(await archivo.arrayBuffer()));
    await actualizarResumen();
    mensaje = "✅ Respaldo restaurado.";
  } catch (e) {
    mensaje = `❌ ${e instanceof Error ? e.message : String(e)}`;
  }
}

iniciar();
</script>

<main>
  <h1>🔨 Fornnido v2</h1>
  <p>En construcción (Fase 4). Las pantallas para registrar llegan en el paso 5.</p>

  {#if error}
    <p class="aviso" role="alert">{error}</p>
  {:else if !abierta}
    <p>Abriendo la base de datos…</p>
  {:else}
    <section aria-label="Base de datos">
      <h2>Base de datos</h2>
      <p data-testid="resumen">{resumen.ejercicios} ejercicios · {resumen.series} series guardadas</p>
      <p class="detalle">
        SQLite {abierta.estado.versionSqlite} ·
        {persistente ? "almacenamiento persistente" : "el navegador podría borrar los datos si falta espacio"}
      </p>
    </section>

    <section aria-label="Respaldo">
      <h2>Respaldo</h2>
      <button onclick={descargar}>⬇️ Descargar respaldo</button>
      <label class="boton">
        ⬆️ Restaurar respaldo
        <input type="file" accept=".db,application/x-sqlite3,application/octet-stream" onchange={restaurar} hidden />
      </label>
      {#if mensaje}<p role="status">{mensaje}</p>{/if}
    </section>
  {/if}

  {#if $hayVersionNueva}
    <button onclick={() => updateServiceWorker(true)}>Hay una versión nueva: toca para actualizar</button>
  {/if}
</main>

<style>
  main { max-width: 40rem; margin: 0 auto; }
  section { background: #2a1d17; border-radius: 0.5rem; padding: 0.25rem 1rem 1rem; margin-bottom: 1rem; }
  .detalle { font-size: 0.85rem; opacity: 0.75; }
  .aviso { background: #5c1f12; border-radius: 0.5rem; padding: 0.75rem 1rem; }
  button, .boton {
    display: block; box-sizing: border-box; width: 100%; padding: 0.75rem; margin-top: 0.5rem; border: 0;
    border-radius: 0.5rem; background: #e8590c; color: #fff; font: inherit; text-align: center; cursor: pointer;
  }
</style>
