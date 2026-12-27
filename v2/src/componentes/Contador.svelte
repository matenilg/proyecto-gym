<!-- Número con botones − y +: se usa con una mano entre series. También se puede escribir. -->
<script lang="ts">
import { redondear } from "../logica/unidades";

let {
  valor = $bindable(),
  paso,
  minimo = 0,
  etiqueta,
}: { valor: number; paso: number; minimo?: number; etiqueta: string } = $props();

const cambiar = (signo: 1 | -1) => {
  valor = Math.max(minimo, redondear(valor + signo * paso, 2)); // redondear: evita 64.99999 al sumar decimales
};
</script>

<div class="contador">
  <button type="button" aria-label={`Bajar ${etiqueta}`} onclick={() => cambiar(-1)}>−</button>
  <input type="number" inputmode="decimal" min={minimo} step="any" aria-label={etiqueta} bind:value={valor} />
  <button type="button" aria-label={`Subir ${etiqueta}`} onclick={() => cambiar(1)}>+</button>
</div>

<style>
  .contador { display: flex; align-items: stretch; gap: 0.35rem; }
  button {
    width: 2.75rem; border: 1px solid var(--borde); border-radius: 0.6rem; background: var(--tarjeta);
    font-size: 1.4rem; line-height: 1;
  }
  input {
    flex: 1; min-width: 0; padding: 0.6rem 0.25rem; border: 1px solid var(--borde); border-radius: 0.6rem;
    background: var(--carbon); text-align: center; font-size: 1.3rem; font-weight: 700;
  }
</style>
