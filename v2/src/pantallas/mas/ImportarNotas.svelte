<!-- Más → Importar desde notas: se pega el texto, se revisa lo que entendió la app y recién ahí se guarda. -->
<script lang="ts">
import type { EjercicioGuardado } from "../../bd/bd";
import type { BaseRemota } from "../../bd/cliente";
import { fechaParaMostrar, hoy } from "../../logica/fechas";
import { interpretar, RIR_POR_DEFECTO } from "../../logica/importarNotas";
import { resumenSesion } from "../../logica/progresion";

let { base, ejercicios, alCambiar }: { base: BaseRemota; ejercicios: EjercicioGuardado[]; alCambiar: () => void } =
  $props();

const EJEMPLO = "22/12\nBanca 60x10, 60x9, 60x8@1\nRemo 60x10x3";
let texto = $state("");
let mensaje = $state("");
let importando = $state(false);
const leido = $derived(interpretar(texto, ejercicios, hoy())); // se vuelve a leer con cada letra; no guarda nada
const unidadDe = (id: number) => ejercicios.find((e) => e.id === id)?.unidadIngreso ?? "kg";

async function importar() {
  if (importando || leido.errores.length > 0 || leido.registros.length === 0) return;
  importando = true;
  try {
    const { importados, omitidos } = await base.importarNotas(leido.registros);
    texto = "";
    mensaje = `Importados: ${importados} ✅${omitidos > 0 ? ` · Omitidos (ya estaban ese día): ${omitidos}` : ""}`;
    alCambiar();
  } catch (e) {
    mensaje = `❌ No se importó nada: ${e instanceof Error ? e.message : String(e)}`; // se guarda todo o nada
  } finally {
    importando = false;
  }
}
</script>

<section class="tarjeta" aria-label="Importar desde notas">
  <h2>📋 Importar desde notas</h2>
  <p class="tenue">
    Una línea con la fecha y debajo «Ejercicio peso x reps», separadas por coma. RIR opcional con @ (60x10@1); si no está,
    se asume {RIR_POR_DEFECTO}. «x3» al final repite la serie 3 veces.
  </p>
  <textarea class="entrada" rows="5" aria-label="Texto de la nota" placeholder={EJEMPLO} bind:value={texto} oninput={() => (mensaje = "")}
  ></textarea>

  {#if leido.errores.length > 0}
    <ul class="errores" aria-label="Líneas con error">
      {#each leido.errores as error (error.numeroLinea)}
        <li>Línea {error.numeroLinea}: «{error.texto.trim()}». {error.mensaje}</li>
      {/each}
    </ul>
  {/if}
  {#if leido.registros.length > 0}
    <ul class="vista" aria-label="Lo que se va a importar">
      {#each leido.registros as r}
        <li>
          <strong>{r.nombre}</strong> <span class="tenue">{fechaParaMostrar(r.fecha)}</span><br />
          {resumenSesion(r.series, unidadDe(r.ejercicioId))}
          {#if r.rirAsumido}<span class="tenue">(RIR {RIR_POR_DEFECTO} asumido)</span>{/if}
        </li>
      {/each}
    </ul>
  {/if}

  {#if leido.errores.length > 0}
    <p>Corrige las líneas con error para poder importar.</p>
  {:else if leido.registros.length > 0}
    <button type="button" class="boton-principal" disabled={importando} onclick={importar}>
      Importar {leido.registros.length} {leido.registros.length === 1 ? "ejercicio" : "ejercicios"}
    </button>
  {/if}
  {#if mensaje}<p role="status">{mensaje}</p>{/if}
</section>

<style>
  h2 { font-size: 1.05rem; }
  textarea { display: block; resize: vertical; }
  ul { margin: 0.75rem 0; padding: 0; list-style: none; }
  li { padding: 0.4rem 0; border-bottom: 1px solid var(--borde); overflow-wrap: anywhere; }
  .errores li { padding-left: 0.6rem; border-left: 0.25rem solid var(--lava); border-bottom: 0; margin-bottom: 0.4rem; }
</style>
