<!-- Gráfico de línea en SVG: un punto por fecha (una sesión, un registro de peso). Al tocar (o arrastrar) muestra la fecha y el valor de la más cercana. -->
<script lang="ts">
import { fechaParaMostrar } from "../logica/fechas";
import { armarGrafico, type Punto, puntoMasCercano } from "../logica/graficos";

let {
  titulo,
  puntos,
  unidad = "",
  soloEnteros = false,
  nombrePunto = "sesión",
}: {
  titulo: string;
  puntos: Punto[];
  unidad?: string;
  soloEnteros?: boolean;
  nombrePunto?: string; // qué es cada punto, para los lectores de pantalla
} = $props();

const ALTO = 180;
let ancho = $state(0); // el ancho real en píxeles: así el texto no se estira ni se achica con la pantalla
let tocado = $state<number | null>(null); // null = el último punto

const grafico = $derived(
  armarGrafico(puntos, { ancho, alto: ALTO, izquierda: 44, derecha: 20, arriba: 10, abajo: 28 }, soloEnteros),
);
const indice = $derived(Math.min(tocado ?? Number.POSITIVE_INFINITY, grafico.puntos.length - 1));
const elegido = $derived(grafico.puntos[indice]);
const linea = $derived(grafico.puntos.map((p) => `${p.x},${p.y}`).join(" "));

const numero = (valor: number) => String(valor).replace(".", ",");
const detalle = $derived(
  elegido ? `${fechaParaMostrar(elegido.fecha)}: ${numero(elegido.valor)}${unidad ? ` ${unidad}` : ""}` : "",
);

function tocar(ev: PointerEvent) {
  const x = ev.clientX - (ev.currentTarget as HTMLElement).getBoundingClientRect().left;
  tocado = puntoMasCercano(grafico.puntos, x);
}

function tecla(ev: KeyboardEvent) {
  const ultimo = grafico.puntos.length - 1;
  const destino = { ArrowLeft: indice - 1, ArrowRight: indice + 1, Home: 0, End: ultimo }[ev.key];
  if (destino === undefined) return;
  ev.preventDefault();
  tocado = Math.max(0, Math.min(ultimo, destino));
}
</script>

<section class="tarjeta" aria-label={titulo}>
  <div class="titulo">
    <h2>{titulo}</h2>
    <span class="detalle">{detalle}</span>
  </div>
  <!-- Para lectores de pantalla y teclado funciona como un control deslizante que recorre los puntos. -->
  <div
    class="lienzo"
    role="slider"
    tabindex="0"
    aria-label={`${titulo}: ${nombrePunto}`}
    aria-valuemin={1}
    aria-valuemax={grafico.puntos.length}
    aria-valuenow={indice + 1}
    aria-valuetext={detalle}
    bind:clientWidth={ancho}
    onpointerdown={tocar}
    onpointermove={tocar}
    onkeydown={tecla}
  >
    {#if ancho > 0}
      <svg width={ancho} height={ALTO} aria-hidden="true">
        {#each grafico.marcasY as marca (marca.valor)}
          <line class="guia" x1="44" x2={ancho - 8} y1={marca.y} y2={marca.y} />
          <text x="36" y={marca.y + 4} text-anchor="end">{numero(marca.valor)}</text>
        {/each}
        {#each grafico.fechasX as { fecha, x } (fecha)}
          <text {x} y={ALTO - 8} text-anchor="middle">{fechaParaMostrar(fecha).slice(0, 5)}</text>
        {/each}
        {#if elegido}<line class="cursor" x1={elegido.x} x2={elegido.x} y1="4" y2={ALTO - 28} />{/if}
        <polyline points={linea} />
        {#each grafico.puntos as p, i (p.fecha)}
          <circle class={{ elegido: i === indice }} cx={p.x} cy={p.y} r={i === indice ? 6 : 4} />
        {/each}
      </svg>
    {/if}
  </div>
</section>

<style>
  .titulo { display: flex; justify-content: space-between; align-items: baseline; gap: 0.5rem; flex-wrap: wrap; }
  h2 { font-size: 1rem; }
  .detalle { color: var(--brasa); font-size: 0.875rem; font-variant-numeric: tabular-nums; }
  /* pan-y: deslizar hacia arriba o abajo mueve la página; hacia los lados recorre los puntos. */
  .lienzo { height: 180px; margin-top: 0.5rem; touch-action: pan-y; cursor: pointer; }
  svg { display: block; }
  text { fill: var(--tenue); font-size: 12px; }
  .guia { stroke: var(--borde); stroke-width: 1; }
  .cursor { stroke: var(--tenue); stroke-width: 1; }
  polyline { fill: none; stroke: var(--lava); stroke-width: 2; stroke-linejoin: round; }
  circle { fill: var(--lava); }
  circle.elegido { fill: var(--brasa); stroke: var(--tarjeta); stroke-width: 2; }
</style>
