<!-- Temporizador de descanso, fijo abajo (sobre las pestañas). Al llegar a 0 vibra, sin sonido.
     Mientras corre, la pantalla no se apaga (Wake Lock): si se apagara, Android pausaría el aviso. -->
<script lang="ts">
import { onDestroy } from "svelte";
import { ajustarDescanso, descanso, marcarAvisado, saltarDescanso } from "../estado/descanso.svelte";
import { avance, debeAvisar, formatoReloj, PATRON_VIBRACION, restante } from "../logica/descanso";

let ahora = $state(Date.now());
const reloj = setInterval(() => (ahora = Date.now()), 250);
onDestroy(() => clearInterval(reloj));

const actual = $derived(descanso.actual);
const faltan = $derived(actual ? restante(actual, ahora) : 0);
const listo = $derived(actual !== null && faltan === 0);

// Vibrar una sola vez al terminar.
$effect(() => {
  if (actual && debeAvisar(actual, ahora)) {
    navigator.vibrate?.(PATRON_VIBRACION);
    marcarAvisado();
  }
});

// Pantalla encendida mientras corre la cuenta (si el navegador lo permite).
let pantalla: WakeLockSentinel | null = null;
async function mantenerPantalla() {
  try {
    if (!pantalla && "wakeLock" in navigator && document.visibilityState === "visible") {
      pantalla = await navigator.wakeLock.request("screen");
      pantalla.addEventListener("release", () => (pantalla = null));
    }
  } catch {
    // no se pudo: el reloj igual funciona
  }
}
function soltarPantalla() {
  pantalla?.release();
  pantalla = null;
}
$effect(() => {
  if (actual && !listo) mantenerPantalla();
  else soltarPantalla();
});
// Al volver a la app, el bloqueo de pantalla se pierde: pedirlo de nuevo.
const alVolver = () => {
  ahora = Date.now();
  if (document.visibilityState === "visible" && actual && !listo) mantenerPantalla();
};
document.addEventListener("visibilitychange", alVolver);
onDestroy(() => {
  document.removeEventListener("visibilitychange", alVolver);
  soltarPantalla();
});
</script>

{#if actual}
  <section class={["descanso", { listo }]} aria-label="Descanso">
    <div class="fila">
      <span>{listo ? "🔨 ¡A la siguiente serie!" : "⏳ Descanso"}</span>
      <span class="reloj" role="timer">{formatoReloj(faltan)}</span>
    </div>
    <div class="pista"><div class="barra" style:width={`${avance(actual, ahora) * 100}%`}></div></div>
    <div class="botones">
      <button type="button" onclick={() => ajustarDescanso(-30)}>−30 s</button>
      <button type="button" onclick={() => ajustarDescanso(30)}>+30 s</button>
      <button type="button" onclick={saltarDescanso}>{listo ? "Cerrar" : "Saltar"}</button>
    </div>
  </section>
{/if}

<style>
  .descanso {
    position: fixed; z-index: 6; left: 50%; bottom: calc(3.4rem + env(safe-area-inset-bottom)); transform: translateX(-50%);
    width: min(40rem, calc(100vw - 1rem)); padding: 0.55rem 0.8rem; border: 1px solid var(--borde);
    border-radius: 0.75rem; background: var(--tarjeta); box-shadow: 0 -4px 18px rgba(0, 0, 0, 0.55);
  }
  .descanso.listo { border-color: var(--lava); background: #3a2014; }
  .fila { display: flex; justify-content: space-between; align-items: baseline; }
  .reloj { font-size: 1.9rem; font-weight: 700; font-variant-numeric: tabular-nums; }
  .pista { height: 6px; margin: 0.35rem 0 0.55rem; border-radius: 3px; background: var(--borde); overflow: hidden; }
  .barra { height: 100%; background: var(--lava); }
  .botones { display: flex; gap: 0.5rem; }
  .botones button { flex: 1; padding: 0.45rem 0; border: 1px solid var(--borde); border-radius: 0.5rem; background: var(--carbon); }
</style>
