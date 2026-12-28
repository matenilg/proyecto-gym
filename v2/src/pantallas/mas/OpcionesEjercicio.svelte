<!-- Más → Opciones del ejercicio: salto y modo. Lo elegido aquí manda sobre la configuración, que no lo pisa al abrir. -->
<script lang="ts">
import type { EjercicioGuardado } from "../../bd/bd";
import type { BaseRemota } from "../../bd/cliente";
import SelectorEjercicio from "../../componentes/SelectorEjercicio.svelte";
import { filtrarEjercicios } from "../../logica/configuracion";
import { aKg, desdeKg, formatearPeso } from "../../logica/unidades";

let {
  base,
  ejercicios,
  alCambiar,
}: { base: BaseRemota; ejercicios: EjercicioGuardado[]; alCambiar: () => Promise<void> } = $props();

let elegido = $state<number | null>(null);
let modos = $state.raw<string[]>([]);
let salto = $state<number | null>(null); // en la unidad del ejercicio
let mensaje = $state("");
const opciones = $derived(filtrarEjercicios([...ejercicios], "Todos")); // alfabético
const ejercicio = $derived(ejercicios.find((e) => e.id === elegido));
const unidad = $derived(ejercicio?.unidadIngreso ?? "kg");
const saltoActual = $derived(ejercicio ? desdeKg(ejercicio.incrementoKg, unidad) : null);
const saltoValido = $derived(salto !== null && salto > 0);

// Parte en el último ejercicio usado en Registrar. Elegir otro aquí no cambia el de Registrar.
async function iniciar() {
  const [ultimo, lista] = await Promise.all([base.leerAjuste("ultimo_ejercicio", ""), base.listarModos()]);
  modos = lista;
  elegido ??= Number(ultimo) || null;
}
iniciar();

// Si el elegido no existe (nada registrado aún, o se borró), se pasa al primero.
$effect(() => {
  if (opciones.length > 0 && modos.length > 0 && !ejercicio) elegido = opciones[0]?.id ?? null;
});
// Al cambiar de ejercicio o de salto guardado, el campo muestra el que se usa.
$effect(() => {
  elegido;
  salto = saltoActual;
});
$effect(() => {
  elegido;
  mensaje = "";
});

async function cambiarSalto(incrementoKg: number | null) {
  if (!ejercicio) return;
  const { id, incrementoConfig } = ejercicio;
  await base.cambiarIncremento(id, incrementoKg);
  await alCambiar();
  mensaje = `Salto: ${formatearPeso(incrementoKg ?? incrementoConfig, unidad)} ✅`;
}

async function cambiarModo(modo: string) {
  if (!ejercicio || modo === ejercicio.modo) return;
  await base.cambiarModo(ejercicio.id, modo);
  await alCambiar();
  mensaje = `Modo ${modo} ✅`;
}
</script>

<section class="tarjeta" aria-label="Opciones del ejercicio">
  <h2>⚙️ Opciones del ejercicio</h2>
  <SelectorEjercicio {opciones} bind:elegido />

  {#if ejercicio}
    <form novalidate onsubmit={(ev) => { ev.preventDefault(); if (salto !== null && saltoValido) cambiarSalto(aKg(salto, unidad)); }}>
      <label>
        Salto ({unidad})
        <span class="tenue">Cuánto sube el peso cuando la sugerencia es «subir».</span>
        <input type="number" inputmode="decimal" step="any" class="entrada" bind:value={salto} />
      </label>
      <button type="submit" class="boton-secundario" disabled={!saltoValido || salto === saltoActual}>Guardar salto</button>
      {#if ejercicio.incrementoPropio !== null}
        <button type="button" class="boton-secundario" onclick={() => cambiarSalto(null)}>
          Volver al original ({formatearPeso(ejercicio.incrementoConfig, unidad)})
        </button>
      {/if}
    </form>

    <h3>Modo</h3>
    <div class="chips" role="radiogroup" aria-label="Modo">
      {#each modos as modo}
        <button type="button" role="radio" class="chip" aria-checked={ejercicio.modo === modo} onclick={() => cambiarModo(modo)}>
          {modo[0]?.toUpperCase()}{modo.slice(1)}
        </button>
      {/each}
    </div>
    <p class="tenue">
      Rango actual: {ejercicio.repMin}–{ejercicio.repMax} reps. Fuerza usa menos repeticiones, más peso y más descanso. La próxima
      sugerencia usa el rango nuevo.
    </p>
  {/if}
  {#if mensaje}<p role="status">{mensaje}</p>{/if}
</section>

<style>
  h2 { font-size: 1.05rem; margin-bottom: 0.6rem; }
  h3 { font-size: 1rem; margin: 1rem 0 0.4rem; }
  form { display: flex; flex-direction: column; gap: 0.6rem; margin-top: 0.85rem; }
  label { display: flex; flex-direction: column; gap: 0.35rem; }
</style>
