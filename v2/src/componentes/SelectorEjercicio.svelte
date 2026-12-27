<!-- Elegir ejercicio: muestra el elegido; al tocarlo abre la lista completa con un buscador. -->
<script lang="ts">
import { normalizar } from "../logica/textos";

type Opcion = { id: number; nombre: string; provisional: boolean };
let { opciones, elegido = $bindable() }: { opciones: Opcion[]; elegido: number | null } = $props();

let abierto = $state(false);
let busqueda = $state("");
const actual = $derived(opciones.find((o) => o.id === elegido));
const filtradas = $derived(opciones.filter((o) => normalizar(o.nombre).includes(normalizar(busqueda))));
const nombre = (o: Opcion) => (o.provisional ? "🆕 " : "") + o.nombre;

function elegir(id: number) {
  elegido = id;
  abierto = false;
  busqueda = "";
}
</script>

<button type="button" class="actual" aria-haspopup="dialog" onclick={() => (abierto = true)}>
  <span>{actual ? nombre(actual) : "Elige un ejercicio"}</span><span aria-hidden="true">▾</span>
</button>

{#if abierto}
  <div class="capa" role="dialog" aria-modal="true" aria-label="Elegir ejercicio">
    <div class="cabecera">
      <!-- svelte-ignore a11y_autofocus -->
      <input type="search" placeholder="Buscar (ej. bulg)" aria-label="Buscar ejercicio" bind:value={busqueda} autofocus />
      <button type="button" class="boton-secundario" onclick={() => (abierto = false)}>Cerrar</button>
    </div>
    <ul>
      {#each filtradas as opcion (opcion.id)}
        <li>
          <button type="button" aria-current={opcion.id === elegido} onclick={() => elegir(opcion.id)}>{nombre(opcion)}</button>
        </li>
      {:else}
        <li class="tenue vacio">Ningún ejercicio coincide con «{busqueda}».</li>
      {/each}
    </ul>
  </div>
{/if}

<style>
  .actual {
    display: flex; justify-content: space-between; width: 100%; padding: 0.8rem 1rem; border: 1px solid var(--borde);
    border-radius: 0.75rem; background: var(--tarjeta); font-size: 1.1rem; font-weight: 700; text-align: left;
  }
  .capa { position: fixed; inset: 0; z-index: 20; display: flex; flex-direction: column; background: var(--carbon); }
  .cabecera { display: flex; gap: 0.5rem; padding: 0.75rem; border-bottom: 1px solid var(--borde); }
  .cabecera input {
    flex: 1; padding: 0.6rem 0.8rem; border: 1px solid var(--borde); border-radius: 0.6rem; background: var(--tarjeta);
  }
  ul { flex: 1; overflow-y: auto; margin: 0; padding: 0; list-style: none; }
  li button {
    width: 100%; padding: 0.85rem 1rem; border: 0; border-bottom: 1px solid var(--tarjeta); background: none; text-align: left;
  }
  li button[aria-current="true"] { color: var(--brasa); font-weight: 700; }
  .vacio { padding: 1rem; }
</style>
