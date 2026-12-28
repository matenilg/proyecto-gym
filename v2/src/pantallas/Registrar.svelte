<!-- Pestaña Registrar: elegir ejercicio, ver la sugerencia y guardar series. -->
<script lang="ts">
import type { EjercicioGuardado } from "../bd/bd";
import type { BaseRemota } from "../bd/cliente";
import type { DatosRegistrar } from "../bd/consultas";
import Contador from "../componentes/Contador.svelte";
import SelectorEjercicio from "../componentes/SelectorEjercicio.svelte";
import { calentamientoHecho, empezarDescanso } from "../estado/descanso.svelte";
import { descansoDespues, seriesCalentamiento } from "../logica/calentamiento";
import { filtrarEjercicios, GRUPOS_POR_DIA } from "../logica/configuracion";
import { fechaParaMostrar, horaActual, hoy } from "../logica/fechas";
import { resumenHorario } from "../logica/metricas";
import { equipoDe } from "../logica/nuevoEjercicio";
import { type Accion, resumenSesion } from "../logica/progresion";
import { aKg, desdeKg, formatearPeso, type Unidad } from "../logica/unidades";

let { base, fecha }: { base: BaseRemota; fecha: string } = $props();

const DIAS = Object.keys(GRUPOS_POR_DIA); // Upper, Lower, Auxiliares, Todos
const ETIQUETA_DIA: Record<string, string> = { Auxiliares: "Aux" };
const ESTILO: Record<Accion, { icono: string; clase: string }> = {
  subir: { icono: "⬆️", clase: "subir" },
  mantener: { icono: "➡️", clase: "mantener" },
  bajar: { icono: "⬇️", clase: "bajar" },
  estancado: { icono: "⚠️", clase: "bajar" },
};
const RIRS = [0, 1, 2, 3, 4]; // 4 significa "4 o más"

let ejercicios = $state<EjercicioGuardado[]>([]);
let tipoDia = $state("Todos");
let elegido = $state<number | null>(null);
let vista = $state("Según el ejercicio"); // ajuste "Mostrar pesos en" (pestaña Más)
let datos = $state<DatosRegistrar | null>(null);
let peso = $state(0); // en la unidad del ejercicio
let repeticiones = $state(6);
let rir = $state(2);
let aviso = $state("");
let guardando = $state(false);

const visibles = $derived(filtrarEjercicios([...ejercicios], tipoDia));
const unidad = $derived<Unidad>(datos?.ejercicio.unidadIngreso ?? "kg");
const unidadVista = $derived<Unidad>(vista === "kg" || vista === "lb" ? vista : unidad);
const esHoy = $derived(fecha === hoy());
const horario = $derived(datos ? resumenHorario(datos.horas) : null);
// Los datos en pantalla son del ejercicio elegido. Mientras llegan los de otro, no se muestra el formulario:
// así nunca se guarda una serie en el ejercicio anterior ni se pisa lo que acabas de escribir.
const listos = $derived(datos !== null && datos.ejercicio.id === elegido);
// Calentamiento sugerido: solo antes de la primera serie del día, hacia el peso de trabajo del formulario.
const calentamiento = $derived(
  datos && datos.hoy.length === 0
    ? seriesCalentamiento(
        datos.iniciales.pesoKg,
        datos.ejercicio.incrementoKg,
        datos.ejercicio.repMin,
        equipoDe(datos.ejercicio),
        datos.ejercicio.tipo,
      )
    : [],
);
const hecha = (indice: number) => calentamientoHecho.has(marcaCalentamiento(indice));
const marcaCalentamiento = (indice: number) => `${fecha}|${elegido}|${indice}`;

function terminarCalentamiento(indice: number) {
  calentamientoHecho.add(marcaCalentamiento(indice));
  empezarDescanso(descansoDespues(indice, calentamiento.length)); // 60 s entre ellas, 90 s antes del trabajo
}
const estilo = $derived(datos?.sugerencia ? ESTILO[datos.sugerencia.accion] : null);

// Al abrir: la lista, el filtro del día y el último ejercicio usado (se guardan en la base, como en la v1).
async function iniciar() {
  const [lista, dia, ultimo, vistaGuardada] = await Promise.all([
    base.listarEjercicios(),
    base.leerAjuste("tipo_dia", "Todos"),
    base.leerAjuste("ultimo_ejercicio", ""),
    base.leerAjuste("vista_unidad", "Según el ejercicio"),
  ]);
  ejercicios = lista;
  tipoDia = DIAS.includes(dia) ? dia : "Todos";
  vista = vistaGuardada;
  const visiblesAhora = filtrarEjercicios([...lista], tipoDia);
  const recordado = visiblesAhora.find((e) => String(e.id) === ultimo);
  elegido = recordado?.id ?? visiblesAhora[0]?.id ?? null;
}
iniciar();

// Si el filtro del día esconde el ejercicio elegido, se pasa al primero visible.
$effect(() => {
  if (ejercicios.length > 0 && !visibles.some((e) => e.id === elegido)) elegido = visibles[0]?.id ?? null;
});

// Cada vez que cambia el ejercicio o la fecha: recargar la sugerencia y rellenar el formulario.
let pedido = 0; // si llegan dos respuestas, solo vale la más reciente
async function cargar(id: number, dia: string, vistaUnidad: string) {
  const este = ++pedido;
  const forzada = vistaUnidad === "kg" || vistaUnidad === "lb" ? vistaUnidad : undefined;
  const nuevos = await base.datosParaRegistrar(id, dia, forzada);
  if (este !== pedido) return;
  datos = nuevos;
  peso = desdeKg(nuevos.iniciales.pesoKg, nuevos.ejercicio.unidadIngreso);
  repeticiones = nuevos.iniciales.repeticiones;
  rir = nuevos.iniciales.rir;
}
$effect(() => {
  if (elegido !== null) {
    cargar(elegido, fecha, vista);
    base.guardarAjuste("ultimo_ejercicio", String(elegido));
  }
});

function elegirDia(dia: string) {
  tipoDia = dia;
  base.guardarAjuste("tipo_dia", dia);
}

async function cambiarUnidad(nueva: Unidad) {
  if (!datos || nueva === unidad) return;
  await base.cambiarUnidad(datos.ejercicio.id, nueva); // se recuerda para la próxima vez
  if (elegido !== null) await cargar(elegido, fecha, vista);
}

async function guardar() {
  if (!datos || !listos || guardando) return;
  if (!(repeticiones > 0)) {
    mostrarAviso("Las repeticiones deben ser al menos 1.");
    return;
  }
  guardando = true;
  try {
    const sesion = await base.sesionDeFecha(fecha);
    // La hora solo tiene sentido si la serie es de hoy (no al completar un día pasado).
    await base.registrarSerie(
      sesion,
      datos.ejercicio.id,
      aKg(peso, unidad),
      repeticiones,
      rir,
      esHoy ? horaActual() : null,
    );
    mostrarAviso("Serie guardada ✅");
    empezarDescanso(datos.parametros.descansoSeg); // 3 min en compuestos, 2 en aislados (según el modo)
    await cargar(datos.ejercicio.id, fecha, vista);
  } finally {
    guardando = false;
  }
}

async function borrarUltima() {
  const ultima = datos?.hoy.at(-1);
  if (!datos || !ultima) return;
  await base.borrarSerie(ultima.id);
  mostrarAviso("Serie borrada");
  await cargar(datos.ejercicio.id, fecha, vista);
}

let temporizadorAviso: ReturnType<typeof setTimeout> | undefined;
function mostrarAviso(texto: string) {
  aviso = texto;
  clearTimeout(temporizadorAviso);
  temporizadorAviso = setTimeout(() => (aviso = ""), 2500);
}
</script>

<div class="pantalla">
  <div class="chips" role="group" aria-label="Tipo de día">
    {#each DIAS as dia}
      <button type="button" class="chip" aria-pressed={tipoDia === dia} onclick={() => elegirDia(dia)}>
        {ETIQUETA_DIA[dia] ?? dia}
      </button>
    {/each}
  </div>

  <SelectorEjercicio opciones={visibles} bind:elegido />

  {#if datos && listos}
    {#if datos.ejercicio.provisional}
      <p class="tenue">🆕 Provisional: lo agregaste a mano y falta aceptarlo.</p>
    {/if}
    <div class="linea-modo">
      <span class="tenue" title={`Ejercicio ${datos.parametros.tipo}. Fuente: ${datos.parametros.fuente}`}>
        {datos.parametros.modo[0]?.toUpperCase()}{datos.parametros.modo.slice(1)} · {datos.ejercicio.repMin}–{datos.ejercicio.repMax} reps · descanso
        {datos.parametros.descanso}
      </span>
      {#if datos.ejercicio.video}<a href={datos.ejercicio.video} target="_blank" rel="noopener">▶️ Ver técnica</a>{/if}
    </div>

    {#if datos.sugerencia && estilo}
      <section class={`tarjeta sugerencia ${estilo.clase}`} aria-label="Sugerencia">
        <h2>{estilo.icono} {datos.sugerencia.accion.toUpperCase()}: {formatearPeso(datos.sugerencia.pesoKg, unidadVista)}</h2>
        <p>{datos.sugerencia.motivo}</p>
        {#if datos.anterior}
          <p class="tenue">
            Última vez ({fechaParaMostrar(datos.anterior[0])}): {resumenSesion(datos.anterior[1], unidadVista)}
          </p>
        {/if}
      </section>
    {:else}
      <section class="tarjeta sugerencia mantener" aria-label="Sugerencia">
        <p>Primera vez con este ejercicio: registra tus series y desde la próxima sesión habrá sugerencia.</p>
      </section>
    {/if}

    {#if calentamiento.length > 0}
      <section class="calentamiento" aria-label="Calentamiento">
        <p class="tenue" title="Series de aproximación antes de la primera serie (no se registran). Fuente: Ribeiro 2020 (40 % y 80 % del peso de trabajo). Descanso: 1 min entre ellas y 1,5 min antes de la serie de trabajo (convención).">
          🔥 Calentamiento: toca cada serie al terminarla para descansar
        </p>
        <div class="chips">
          {#each calentamiento as [pesoKg, reps], indice}
            <button type="button" class="chip" aria-pressed={hecha(indice)} onclick={() => terminarCalentamiento(indice)}>
              {hecha(indice) ? "✅ " : ""}{datos.ejercicio.sumaPesoCorporal ? "sin lastre" : formatearPeso(pesoKg, unidadVista)} × {reps}
            </button>
          {/each}
        </div>
      </section>
    {/if}

    <form class="formulario" onsubmit={(ev) => { ev.preventDefault(); guardar(); }}>
      <div class="campos">
        <div class="campo">
          <div class="etiqueta">
            <span>{datos.ejercicio.sumaPesoCorporal ? "Lastre" : "Peso"}</span>
            <span class="unidades" role="radiogroup" aria-label="Unidad del ejercicio">
              {#each ["kg", "lb"] as const as u}
                <button type="button" role="radio" class="chip" aria-checked={unidad === u} onclick={() => cambiarUnidad(u)}>{u}</button>
              {/each}
            </span>
          </div>
          <Contador bind:valor={peso} paso={desdeKg(datos.ejercicio.incrementoKg, unidad)} etiqueta="peso" />
        </div>
        <div class="campo">
          <div class="etiqueta"><span>Repeticiones</span></div>
          <Contador bind:valor={repeticiones} paso={1} minimo={1} etiqueta="repeticiones" />
        </div>
      </div>

      <div class="campo">
        <div class="etiqueta"><span>RIR <span class="tenue">(repeticiones en reserva)</span></span></div>
        <div class="chips" role="radiogroup" aria-label="RIR">
          {#each RIRS as valor}
            <button type="button" role="radio" class="chip" aria-checked={rir === valor} onclick={() => (rir = valor)}>
              {valor === 4 ? "4+" : valor}
            </button>
          {/each}
        </div>
      </div>

      <button type="submit" class="boton-principal" disabled={guardando}>GUARDAR SERIE</button>
    </form>

    <section class="hoy" aria-label="Series del día">
      <h3>{esHoy ? "Hoy" : fechaParaMostrar(fecha)} · {datos.ejercicio.nombre}</h3>
      {#if datos.hoy.length === 0}
        <p class="tenue">Todavía no hay series.</p>
      {:else}
        <ol>
          {#each datos.hoy as { id, serie: s } (id)}
            <li>{formatearPeso(s.pesoKg, unidadVista)} × {s.repeticiones} <span class="tenue">RIR {s.rir === 4 ? "4+" : s.rir}</span></li>
          {/each}
        </ol>
        <button type="button" class="boton-secundario" onclick={borrarUltima}>Borrar última</button>
      {/if}
      {#if horario}<p class="tenue">⏱️ Sesión: {horario}</p>{/if}
    </section>
  {:else if ejercicios.length > 0 && visibles.length === 0}
    <p class="tenue">No hay ejercicios para este tipo de día.</p>
  {/if}

  {#if aviso}<p class="aviso" role="status">{aviso}</p>{/if}
</div>

<style>
  .pantalla { display: flex; flex-direction: column; gap: 0.85rem; }
  .linea-modo { display: flex; justify-content: space-between; align-items: center; gap: 0.5rem; flex-wrap: wrap; }
  .linea-modo a { color: var(--brasa); white-space: nowrap; }
  .sugerencia { border-left: 0.35rem solid var(--bronce); }
  .sugerencia h2 { font-size: 1.25rem; }
  .sugerencia p { margin: 0.4rem 0 0; }
  .sugerencia.subir { border-left-color: #5fae4e; }
  .sugerencia.mantener { border-left-color: var(--bronce); }
  .sugerencia.bajar { border-left-color: var(--lava); }
  .formulario { display: flex; flex-direction: column; gap: 0.85rem; }
  /* minmax(0, 1fr): sin esto, una columna no se achica más que su contenido y la página se sale del teléfono. */
  .campos { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0.75rem; }
  .campo { display: flex; flex-direction: column; gap: 0.35rem; min-width: 0; }
  .etiqueta { display: flex; justify-content: space-between; align-items: center; min-height: 2rem; }
  .unidades { display: flex; gap: 0.25rem; }
  .unidades .chip { padding: 0.15rem 0.55rem; font-size: 0.8rem; }
  .calentamiento p { margin: 0 0 0.4rem; }
  .hoy ol { margin: 0.5rem 0; padding-left: 1.5rem; }
  .hoy li { padding: 0.15rem 0; }
  .aviso {
    position: fixed; left: 50%; bottom: 5.5rem; transform: translateX(-50%); margin: 0; padding: 0.6rem 1rem;
    border-radius: 999px; background: var(--brasa); color: var(--carbon); font-weight: 700; z-index: 10;
  }
</style>
