<!-- Más → Peso corporal (opcional): un registro por día, con su propia fecha (no la de la sesión). -->
<script lang="ts">
import type { BaseRemota } from "../../bd/cliente";
import Grafico from "../../componentes/Grafico.svelte";
import { fechaParaMostrar, hoy } from "../../logica/fechas";
import {
  cambioDesdeElPrimero,
  type HistorialPeso,
  PESO_MAXIMO,
  PESO_MINIMO,
  pesoInicial,
  pesoValido,
  ultimoRegistro,
} from "../../logica/pesoCorporal";
import { redondear } from "../../logica/unidades";

let { base }: { base: BaseRemota } = $props();

let historial = $state.raw<HistorialPeso>([]);
let fecha = $state(hoy());
let peso = $state<number | null>(null); // null = campo vacío
let mensaje = $state("");
const yaRegistrado = $derived(historial.some(([f]) => f === fecha));
const cambio = $derived(cambioDesdeElPrimero(historial));
const puntos = $derived(historial.map(([f, valor]) => ({ fecha: f, valor })));

async function cargar() {
  historial = await base.historialPesoCorporal();
  peso = pesoInicial(historial, fecha);
}
cargar();

function elegirFecha(nueva: string) {
  fecha = nueva || hoy();
  peso = pesoInicial(historial, fecha);
  mensaje = "";
}

async function guardar() {
  if (!pesoValido(peso)) {
    mensaje = `Escribe un peso entre ${PESO_MINIMO} y ${PESO_MAXIMO} kg.`;
    return;
  }
  const dia = fecha; // por si cambias la fecha mientras se guarda
  await base.guardarPesoCorporal(dia, redondear(peso, 1));
  await cargar();
  mensaje = `Peso del ${fechaParaMostrar(dia)} guardado ✅`;
}

async function borrar() {
  const dia = fecha;
  await base.borrarPesoCorporal(dia);
  await cargar();
  mensaje = `Peso del ${fechaParaMostrar(dia)} borrado`;
}
</script>

<section class="tarjeta" aria-label="Peso corporal">
  <h2>⚖️ Peso corporal <span class="tenue">(opcional)</span></h2>
  <p>
    {ultimoRegistro(historial) ?? "Todavía no hay registros."}
    {#if cambio}<br /><span class="tenue">{cambio}</span>{/if}
  </p>
  <form novalidate onsubmit={(ev) => { ev.preventDefault(); guardar(); }}>
    <div class="campos">
      <label>
        Fecha
        <input type="date" class="entrada" max={hoy()} value={fecha} onchange={(e) => elegirFecha(e.currentTarget.value)} />
      </label>
      <label>
        Peso (kg)
        <input type="number" inputmode="decimal" step="0.1" class="entrada" placeholder="ej. 63,8" bind:value={peso} />
      </label>
    </div>
    <button type="submit" class="boton-principal">Guardar peso</button>
    {#if yaRegistrado}
      <button type="button" class="boton-secundario" onclick={borrar}>Borrar el del {fechaParaMostrar(fecha)}</button>
    {/if}
  </form>
  {#if mensaje}<p role="status">{mensaje}</p>{/if}
</section>

<!-- Desde 2 registros: con uno solo no hay evolución que mostrar. Siempre en kg, como el registro. -->
{#if puntos.length >= 2}
  <Grafico titulo="Evolución del peso" unidad="kg" nombrePunto="registro" {puntos} />
{/if}

<style>
  h2 { font-size: 1.05rem; }
  form { display: flex; flex-direction: column; gap: 0.6rem; }
  .campos { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0.75rem; }
  label { display: flex; flex-direction: column; gap: 0.35rem; }
</style>
