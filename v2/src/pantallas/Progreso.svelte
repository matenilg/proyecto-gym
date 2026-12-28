<!-- Pestaña Progreso: cómo ha ido un ejercicio, sesión a sesión. Solo muestra: no cambia ningún dato. -->
<script lang="ts">
import type { EjercicioGuardado } from "../bd/bd";
import type { BaseRemota } from "../bd/cliente";
import type { DatosProgreso } from "../bd/consultas";
import Grafico from "../componentes/Grafico.svelte";
import SelectorEjercicio from "../componentes/SelectorEjercicio.svelte";
import { filtrarEjercicios, GRUPOS_POR_DIA } from "../logica/configuracion";
import { fechaParaMostrar } from "../logica/fechas";
import { desdeKg, type Unidad } from "../logica/unidades";

let { base }: { base: BaseRemota } = $props();

const DIAS = Object.keys(GRUPOS_POR_DIA);
const ETIQUETA_DIA: Record<string, string> = { Auxiliares: "Aux" };

let ejercicios = $state<EjercicioGuardado[]>([]);
let tipoDia = $state("Todos");
let elegido = $state<number | null>(null);
let vista = $state("Según el ejercicio"); // ajuste "Mostrar pesos en" (pestaña Más)
let datos = $state<DatosProgreso | null>(null);
let comoTabla = $state(false);

const visibles = $derived(filtrarEjercicios([...ejercicios], tipoDia));
const listos = $derived(datos !== null && datos.ejercicio.id === elegido);
const unidad = $derived<Unidad>(vista === "kg" || vista === "lb" ? vista : (datos?.ejercicio.unidadIngreso ?? "kg"));
const nombrePeso = $derived(datos?.ejercicio.sumaPesoCorporal ? "Lastre" : "Peso");
const filas = $derived(
  (datos?.sesiones ?? []).map((s) => ({
    fecha: s.fecha,
    peso: desdeKg(s.pesoKg, unidad),
    reps: s.repsTotal,
    e1rm: s.e1rmKg === null ? null : desdeKg(s.e1rmKg, unidad),
  })),
);
const puntos1rm = $derived(filas.flatMap((f) => (f.e1rm === null ? [] : [{ fecha: f.fecha, valor: f.e1rm }])));
const cargaUsada = $derived(
  datos?.ejercicio.sumaPesoCorporal
    ? "peso corporal + lastre"
    : datos?.ejercicio.mancuernas === 2
      ? "el peso de las 2 mancuernas"
      : "el peso registrado",
);
const numero = (valor: number) => String(valor).replace(".", ",");

// Abre en el último ejercicio registrado. Lo que se elige aquí no se recuerda: mirar el progreso de otro
// ejercicio no debe cambiar el que estás registrando.
async function iniciar() {
  const [lista, dia, ultimo, vistaGuardada] = await Promise.all([
    base.listarEjercicios(),
    base.leerAjuste("tipo_dia", "Todos"),
    base.leerAjuste("ultimo_ejercicio", ""),
    base.leerAjuste("vista_unidad", "Según el ejercicio"),
  ]);
  tipoDia = DIAS.includes(dia) ? dia : "Todos";
  vista = vistaGuardada;
  const visiblesAhora = filtrarEjercicios([...lista], tipoDia);
  elegido = (visiblesAhora.find((e) => String(e.id) === ultimo) ?? visiblesAhora[0])?.id ?? null;
  ejercicios = lista;
}
iniciar();

// Si el filtro del día esconde el ejercicio elegido, se pasa al primero visible.
$effect(() => {
  if (ejercicios.length > 0 && !visibles.some((e) => e.id === elegido)) elegido = visibles[0]?.id ?? null;
});

let pedido = 0; // si llegan dos respuestas, solo vale la más reciente
async function cargar(id: number) {
  const este = ++pedido;
  const nuevos = await base.datosParaProgreso(id);
  if (este === pedido) datos = nuevos;
}
$effect(() => {
  if (elegido !== null) cargar(elegido);
});
</script>

<div class="pantalla">
  <div class="chips" role="group" aria-label="Tipo de día">
    {#each DIAS as dia}
      <button type="button" class="chip" aria-pressed={tipoDia === dia} onclick={() => (tipoDia = dia)}>
        {ETIQUETA_DIA[dia] ?? dia}
      </button>
    {/each}
  </div>

  <SelectorEjercicio opciones={visibles} bind:elegido />

  {#if datos && listos}
    {#if filas.length < 2}
      <p class="tarjeta">
        {filas.length === 0 ? "Todavía no hay sesiones de este ejercicio." : "Hay 1 sesión de este ejercicio."}
        Se necesitan al menos 2 para ver una tendencia.
      </p>
    {:else}
      <!-- Tres gráficos separados, nunca uno con dos ejes: cada medida tiene su escala. -->
      {#key datos.ejercicio.id}
        <Grafico titulo={nombrePeso} {unidad} puntos={filas.map((f) => ({ fecha: f.fecha, valor: f.peso }))} />
        <Grafico titulo="Repeticiones totales" soloEnteros puntos={filas.map((f) => ({ fecha: f.fecha, valor: f.reps }))} />
        {#if puntos1rm.length > 0}
          <Grafico titulo="1RM estimado" {unidad} puntos={puntos1rm} />
          <p class="tenue">
            1RM estimado: fórmula de Epley con la mejor serie de cada sesión, usando reps + RIR y {cargaUsada}. Es poco
            precisa sobre ~10 reps: sirve para ver la tendencia.
          </p>
        {:else}
          <p class="tarjeta">Para ver el 1RM estimado de este ejercicio falta registrar tu peso corporal.</p>
        {/if}
      {/key}

      <button type="button" class="boton-secundario" aria-expanded={comoTabla} onclick={() => (comoTabla = !comoTabla)}>
        {comoTabla ? "Ocultar tabla" : "Ver como tabla"}
      </button>
      {#if comoTabla}
        <table>
          <thead>
            <tr>
              <th scope="col">Fecha</th><th scope="col">{nombrePeso} ({unidad})</th><th scope="col">Reps</th>
              <th scope="col">1RM ({unidad})</th>
            </tr>
          </thead>
          <tbody>
            {#each filas.toReversed() as f (f.fecha)}
              <tr>
                <td>{fechaParaMostrar(f.fecha)}</td><td>{numero(f.peso)}</td><td>{f.reps}</td>
                <td>{f.e1rm === null ? "–" : numero(f.e1rm)}</td>
              </tr>
            {/each}
          </tbody>
        </table>
      {/if}
    {/if}
  {:else if ejercicios.length > 0 && visibles.length === 0}
    <p class="tenue">No hay ejercicios para este tipo de día.</p>
  {/if}
</div>

<style>
  .pantalla { display: flex; flex-direction: column; gap: 0.85rem; }
  p { margin: 0; }
  table { width: 100%; border-collapse: collapse; font-size: 0.9rem; font-variant-numeric: tabular-nums; }
  th { color: var(--tenue); font-weight: 400; }
  th, td { padding: 0.45rem 0.25rem; border-bottom: 1px solid var(--borde); text-align: right; }
  th:first-child, td:first-child { text-align: left; }
</style>
