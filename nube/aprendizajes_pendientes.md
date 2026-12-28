## 28-12-2026 · Gráficos de Progreso en la v2 (SVG propio)

**Qué se hizo.** La pestaña Progreso muestra tres gráficos por ejercicio: peso, repeticiones totales y 1RM
estimado. Los dibuja un componente propio (`v2/src/componentes/Grafico.svelte`), sin librería.

**El concepto detrás.** Un gráfico es una conversión de escalas: pasar de «fecha y kilos» a «píxeles».
- Escala lineal: `(valor - minimo) / (maximo - minimo)` da un número entre 0 y 1; multiplicado por el ancho, da
  la posición. En SVG la Y crece hacia abajo, por eso en vertical se resta.
- SVG es texto, como el HTML: `<polyline>` es la línea, `<circle>` cada punto y `<text>` los rótulos.
- Los cálculos van en `logica/graficos.ts`, separados del dibujo: así se prueban sin abrir un navegador.
- `$derived` (Svelte) recalcula solo: si cambian los datos o el ancho de la pantalla, el gráfico se rehace.

**Cómo hacerlo yo.**
1. Escribir la función de escala y probarla con 3 puntos que pueda calcular a mano.
2. Dibujar un `<circle>` por punto con esas posiciones y después unirlos con `<polyline>`.
3. Agregar los rótulos y, al final, el toque: buscar el punto con la X más cercana al dedo.
4. Ejercicio: cambiar `maximo = 4` en `fechasDelEje` y ver qué pasa con las fechas y con sus pruebas.
