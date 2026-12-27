<!-- Pantalla principal de la v2. Por ahora: comprobar que la lógica traducida corre y que el PWA avisa de versiones nuevas. -->
<script lang="ts">
import { useRegisterSW } from "virtual:pwa-register/svelte";
import { serie, sugerirProximaSesion } from "./logica/progresion";

const ejemplo = sugerirProximaSesion([[serie(60, 12, 2), serie(60, 12, 2), serie(60, 12, 2)]], {
  repMin: 6,
  repMax: 12,
  incrementoKg: 5,
});

const { needRefresh: hayVersionNueva, updateServiceWorker } = useRegisterSW();
</script>

<main>
  <h1>🔨 Fornnido v2</h1>
  <p>En construcción (Fase 4). La lógica ya corre en TypeScript:</p>
  <p class="sugerencia"><strong>{ejemplo.accion}: {ejemplo.pesoKg} kg</strong><br />{ejemplo.motivo}</p>

  {#if $hayVersionNueva}
    <button onclick={() => updateServiceWorker(true)}>Hay una versión nueva: toca para actualizar</button>
  {/if}
</main>

<style>
  main { max-width: 40rem; margin: 0 auto; }
  .sugerencia { background: #2a1d17; border-radius: 0.5rem; padding: 0.75rem 1rem; }
  button { width: 100%; padding: 0.75rem; border: 0; border-radius: 0.5rem; background: #e8590c; color: #fff; }
</style>
