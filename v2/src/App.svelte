<!-- Estructura de Fornnido v2: cabecera con la fecha, la pestaña elegida y las pestañas abajo. -->
<script lang="ts">
import { useRegisterSW } from "virtual:pwa-register/svelte";
import { abrirBase, type BaseAbierta, pedirAlmacenamientoPersistente } from "./bd/cliente";
import Temporizador from "./componentes/Temporizador.svelte";
import { descanso } from "./estado/descanso.svelte";
import { fechaParaMostrar, hoy } from "./logica/fechas";
import Mas from "./pantallas/Mas.svelte";
import Progreso from "./pantallas/Progreso.svelte";
import Registrar from "./pantallas/Registrar.svelte";

const { needRefresh: hayVersionNueva, updateServiceWorker } = useRegisterSW();

type Pestana = "registrar" | "progreso" | "mas";
const PESTANAS: { id: Pestana; texto: string }[] = [
  { id: "registrar", texto: "🏋️ Registrar" },
  { id: "progreso", texto: "📈 Progreso" },
  { id: "mas", texto: "☰ Más" },
];

// $state.raw: la conexión se guarda tal cual ($state la envolvería y escondería las funciones del worker).
let abierta: BaseAbierta | null = $state.raw(null);
let error = $state("");
let persistente: boolean | null = $state(null);
let pestana: Pestana = $state("registrar");
let fecha = $state(hoy());
let version = $state(0); // sube cuando cambian los datos desde Más (ej. restaurar): Registrar se vuelve a crear

async function iniciar() {
  try {
    persistente = await pedirAlmacenamientoPersistente();
    abierta = await abrirBase();
  } catch (e) {
    error = e instanceof Error ? e.message : String(e);
  }
}
iniciar();
</script>

<header>
  <h1>🔨 Fornnido</h1>
  <label class="fecha">
    <span>{fecha === hoy() ? "Hoy " : ""}{fechaParaMostrar(fecha)}</span>
    <input type="date" aria-label="Fecha" max={hoy()} value={fecha} onchange={(e) => (fecha = e.currentTarget.value || hoy())} />
  </label>
</header>

{#if fecha !== hoy()}
  <div class="atrasada" role="note">
    Registrando el {fechaParaMostrar(fecha)}
    <button type="button" class="boton-secundario" onclick={() => (fecha = hoy())}>Volver a hoy</button>
  </div>
{/if}

<main class={{ "con-descanso": descanso.actual !== null }}>
  {#if error}
    <p class="tarjeta error" role="alert">{error}</p>
  {:else if !abierta}
    <p class="tenue">Abriendo…</p>
  {:else if pestana === "registrar"}
    {#key version}<Registrar base={abierta.base} {fecha} />{/key}
  {:else if pestana === "progreso"}
    <Progreso base={abierta.base} />
  {:else}
    <Mas {abierta} {persistente} alCambiar={() => version++} />
  {/if}

  {#if $hayVersionNueva}
    <button type="button" class="boton-principal" onclick={() => updateServiceWorker(true)}>
      Hay una versión nueva: toca para actualizar
    </button>
  {/if}
</main>

<Temporizador />

<nav aria-label="Secciones">
  {#each PESTANAS as p}
    <button type="button" aria-current={pestana === p.id ? "page" : undefined} onclick={() => (pestana = p.id)}>{p.texto}</button>
  {/each}
</nav>

<style>
  header {
    position: sticky; top: 0; z-index: 5; display: flex; justify-content: space-between; align-items: center;
    padding: 0.75rem 1rem; background: var(--carbon); border-bottom: 1px solid var(--tarjeta);
  }
  h1 { font-size: 1.15rem; color: var(--brasa); }
  .fecha { position: relative; padding: 0.35rem 0.75rem; border: 1px solid var(--borde); border-radius: 999px; }
  /* El selector de fecha queda invisible encima del texto: al tocar, se abre el calendario del teléfono. */
  .fecha input { position: absolute; inset: 0; opacity: 0; width: 100%; cursor: pointer; }
  .atrasada {
    display: flex; justify-content: space-between; align-items: center; gap: 0.5rem; padding: 0.5rem 1rem;
    background: #6b3a12; color: var(--brasa); font-weight: 700;
  }
  main { max-width: 40rem; margin: 0 auto; padding: 1rem 1rem 6rem; }
  main.con-descanso { padding-bottom: 14rem; } /* que el temporizador no tape lo último de la página */
  .error { background: #5c1f12; }
  nav {
    position: fixed; left: 0; right: 0; bottom: 0; z-index: 5; display: flex; background: var(--tarjeta);
    border-top: 1px solid var(--borde); padding-bottom: env(safe-area-inset-bottom);
  }
  nav button { flex: 1; padding: 0.85rem 0.25rem; border: 0; background: none; color: var(--tenue); }
  nav button[aria-current="page"] { color: var(--brasa); font-weight: 700; }
</style>
