<!-- Más → Agregar ejercicio a mano: queda provisional (🆕) y se usa al tiro. «Proponer» abre un issue de GitHub ya escrito. -->
<script lang="ts">
import type { EjercicioGuardado } from "../../bd/bd";
import type { BaseRemota } from "../../bd/cliente";
import Contador from "../../componentes/Contador.svelte";
import { EQUIPOS, type Equipo, GRUPOS, type Grupo, type TipoEjercicio } from "../../logica/equipo";
import { armarEjercicio, validar } from "../../logica/nuevoEjercicio";
import { normalizarVideo, urlPropuesta } from "../../logica/propuesta";
import { formatearPeso } from "../../logica/unidades";

let {
  base,
  ejercicios,
  alCambiar,
}: { base: BaseRemota; ejercicios: EjercicioGuardado[]; alCambiar: () => Promise<void> } = $props();

const TIPOS: TipoEjercicio[] = ["compuesto", "aislado"];
let nombre = $state("");
let grupo = $state<Grupo>("push");
let tipo = $state<TipoEjercicio>("compuesto");
let equipo = $state<Equipo>("Barra");
let mancuernas = $state(2);
let repMin = $state(8);
let repMax = $state(12);
let video = $state("");
let errores = $state.raw<string[]>([]);
let mensaje = $state("");
let guardando = $state(false);
let porBorrar = $state<number | null>(null); // el provisional que espera confirmación
const provisionales = $derived(ejercicios.filter((e) => e.provisional));
// Se propone con su rango original: configuracion.py lo carga en hipertrofia, y el de fuerza (3–6) no calza ahí.
const propuesta = (e: EjercicioGuardado) => urlPropuesta({ ...e, repMin: e.repMinConfig, repMax: e.repMaxConfig });

async function agregar() {
  if (guardando) return;
  guardando = true;
  mensaje = "";
  try {
    const modoId = await base.idDelModo("hipertrofia"); // los nuevos parten en hipertrofia, como los demás
    if (modoId === null) throw new Error("Falta el modo hipertrofia.");
    const nuevo = armarEjercicio(nombre, grupo, tipo, equipo, mancuernas, repMin, repMax);
    const problemas = validar(
      nuevo,
      ejercicios.map((e) => e.nombre),
      await base.rangoDelModo(modoId),
    );
    let link: string | null = null;
    try {
      link = normalizarVideo(video);
    } catch (e) {
      problemas.push(e instanceof Error ? e.message : String(e));
    }
    errores = problemas;
    if (problemas.length > 0) return;
    await base.guardarEjercicio({ ...nuevo, modoId, video: link, provisional: true });
    await alCambiar();
    nombre = "";
    video = "";
    mensaje = `«${nuevo.nombre}» agregado ✅ Ya puedes registrarlo.`;
  } catch (e) {
    errores = [e instanceof Error ? e.message : String(e)];
  } finally {
    guardando = false;
  }
}

async function borrar(e: EjercicioGuardado) {
  await base.borrarEjercicioProvisional(e.id);
  porBorrar = null;
  await alCambiar();
  mensaje = `«${e.nombre}» borrado`;
}
</script>

<section class="tarjeta" aria-label="Agregar ejercicio">
  <details>
    <summary>➕ Agregar ejercicio a mano</summary>
    <p class="tenue">Ya tienes {ejercicios.length} en la lista. Úsalo solo si el tuyo no aparece.</p>
    <form novalidate onsubmit={(ev) => { ev.preventDefault(); agregar(); }}>
      <label>Nombre <input type="text" class="entrada" placeholder="ej. Remo Meadows" bind:value={nombre} /></label>
      <label>
        Grupo
        <select class="entrada" bind:value={grupo}>
          {#each Object.entries(GRUPOS) as [id, texto]}<option value={id}>{texto}</option>{/each}
        </select>
      </label>
      <div>
        <div class="titulo">Tipo <span class="tenue">(compuesto: varias articulaciones, más descanso)</span></div>
        <div class="chips" role="radiogroup" aria-label="Tipo">
          {#each TIPOS as t}
            <button type="button" role="radio" class="chip" aria-checked={tipo === t} onclick={() => (tipo = t)}>
              {t[0]?.toUpperCase()}{t.slice(1)}
            </button>
          {/each}
        </div>
      </div>
      <label>
        Equipo
        <select class="entrada" bind:value={equipo}>
          {#each Object.entries(EQUIPOS) as [id, datos]}
            <option value={id}>{id} (saltos de {formatearPeso(datos.incrementoKg, datos.unidadIngreso)})</option>
          {/each}
        </select>
      </label>
      {#if equipo === "Mancuernas"}
        <div class="chips" role="radiogroup" aria-label="Cantidad de mancuernas">
          {#each [1, 2] as n}
            <button type="button" role="radio" class="chip" aria-checked={mancuernas === n} onclick={() => (mancuernas = n)}>
              {n === 1 ? "Una (unilateral)" : "Dos"}
            </button>
          {/each}
        </div>
      {/if}
      <div class="campos">
        <div><div class="titulo">Reps mínimo</div><Contador bind:valor={repMin} paso={1} minimo={1} etiqueta="reps mínimo" /></div>
        <div><div class="titulo">Reps máximo</div><Contador bind:valor={repMax} paso={1} minimo={1} etiqueta="reps máximo" /></div>
      </div>
      <label>
        Video de YouTube (opcional)
        <input type="url" class="entrada" placeholder="Pega el link de Compartir" bind:value={video} />
      </label>
      {#if errores.length > 0}
        <ul class="errores" role="alert">{#each errores as error}<li>{error}</li>{/each}</ul>
      {/if}
      <button type="submit" class="boton-principal" disabled={guardando}>Agregar</button>
    </form>
  </details>
  {#if mensaje}<p role="status">{mensaje}</p>{/if}

  {#if provisionales.length > 0}
    <h3>Provisionales <span class="tenue">(falta aceptarlos)</span></h3>
    <p class="tenue">«Proponer» abre GitHub con todo escrito: solo toca «Create». El issue es público.</p>
    <ul class="provisionales">
      {#each provisionales as p (p.id)}
        <li aria-label={p.nombre}>
          🆕 {p.nombre}
          {#if porBorrar === p.id}
            <p>¿Borrar «{p.nombre}» y todas sus series? No se puede deshacer.</p>
            <div class="chips">
              <button type="button" class="boton-secundario" onclick={() => (porBorrar = null)}>Cancelar</button>
              <button type="button" class="boton-secundario" onclick={() => borrar(p)}>Sí, borrar</button>
            </div>
          {:else}
            <div class="chips">
              <a class="boton-secundario" href={propuesta(p)} target="_blank" rel="noopener">📨 Proponer</a>
              <button type="button" class="boton-secundario" onclick={() => (porBorrar = p.id)}>🗑️ Borrar</button>
            </div>
          {/if}
        </li>
      {/each}
    </ul>
  {/if}
</section>

<style>
  summary { font-size: 1.05rem; font-weight: 700; cursor: pointer; }
  h3 { font-size: 1rem; margin-top: 1rem; }
  form { display: flex; flex-direction: column; gap: 0.85rem; }
  label { display: flex; flex-direction: column; gap: 0.35rem; }
  .titulo { margin-bottom: 0.35rem; }
  .campos { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0.75rem; }
  .errores { margin: 0; padding: 0.5rem 0.5rem 0.5rem 1.5rem; border-left: 0.25rem solid var(--lava); }
  .provisionales { margin: 0; padding: 0; list-style: none; }
  .provisionales li { padding: 0.6rem 0; border-top: 1px solid var(--borde); }
  .provisionales .chips { margin-top: 0.5rem; }
  .provisionales a { color: inherit; text-decoration: none; }
</style>
