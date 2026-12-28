## 28-12-2026 · El service worker de la v1 ya no borra los cachés de la v2

**Qué se hizo:** en `v1/construir_web.py`, el service worker borra al activarse solo los cachés cuyo nombre empieza con `fornnido-v1`. Antes borraba todos los que no fueran el suyo. Se agregaron dos pruebas y se regeneró `docs/sw.js`.

**El concepto:** el navegador guarda los cachés por **origen** (protocolo + dominio + puerto), no por carpeta. `/proyecto-gym/` y `/proyecto-gym/v2/` son el mismo origen, así que cada app ve y puede borrar los cachés de la otra. El alcance (*scope*) del service worker sí va por carpeta, pero solo decide qué páginas atiende. Por eso cada app debe usar un prefijo propio en el nombre de sus cachés y limpiar solo ese prefijo. La base de datos no corría riesgo: la v1 la guarda en IndexedDB y la v2 en OPFS, no en estos cachés.

**Cómo hacerlo yo:**
1. Reproducir el error antes de corregirlo: servir las dos apps desde el mismo dominio, abrir la v2, actualizar la v1, cortar el servidor y volver a abrir la v2.
2. Ver los cachés en el navegador: F12 > Application > Cache Storage.
3. Filtrar antes de borrar: `nombre.startsWith(PREFIJO) && nombre !== CACHE`.
4. Comprobar que la prueba nueva falla con el código viejo. Si pasa con los dos, no prueba nada.
5. Ejecutar `construir_web.py`: `docs/sw.js` es un archivo generado y no se edita a mano.

## 28-12-2026: preparar la nube sin descargar Chromium

**Qué se hizo.** `nube/preparar.sh` fallaba en su último paso: la red de la nube bloquea `cdn.playwright.dev`,
de donde Playwright baja el navegador. Ahora el script y `v2/playwright.config.ts` usan el Chromium que la
máquina ya trae en `/opt/pw-browsers/chromium`. En el PC y en GitHub Actions no cambia nada.

**El concepto detrás.** Un script con `set -e` se detiene en el primer error, así que un solo paso que falla
hace fallar toda la preparación. En vez de suponer cómo es la máquina, el código pregunta: «¿existe este
archivo?». Si existe, lo usa; si no, sigue el camino normal. Así sirve en varios lugares.

**Cómo hacerlo yo.**
1. Leer el error y ubicar qué paso falla (aquí, la descarga).
2. En Bash, `if [ -x ruta ]; then ... else ... fi` pregunta si el archivo existe y se puede ejecutar.
3. En TypeScript, `existsSync(ruta)` hace casi lo mismo (solo mira si existe). En Python sería `Path(ruta).exists()`.
4. En Playwright, `launchOptions: { executablePath: ruta }` indica qué navegador abrir.
5. Probar desde cero: borrar `.venv` y `v2/node_modules`, correr el script y después las pruebas.

**Ojo.** Ese Chromium no es la versión exacta que espera Playwright. Las pruebas pasan, pero si una falla solo
en la nube, la diferencia de versión es lo primero que hay que sospechar.

## 28-12-2026 · v2: pantalla Más (peso corporal, importar notas, opciones del ejercicio)

**Qué se hizo:** cuatro secciones nuevas en Más, cada una en su archivo (`v2/src/pantallas/mas/`), la confirmación al restaurar un respaldo y la traducción de «Proponer» (`v2/src/logica/propuesta.ts`).

**El concepto detrás:**

- **Un componente por sección.** Un `.svelte` se parece a una clase: tiene sus datos (`$state`) y sus funciones. Recibe parámetros con `$props()`, como los de `__init__`.
- **Los datos compartidos viven arriba.** `Mas.svelte` tiene la única lista de ejercicios y se la pasa a las secciones. Cuando una cambia algo, llama a `alCambiar()` y Más vuelve a leer la base. Si cada sección tuviera su copia, quedarían distintas.
- **`$derived` es un valor calculado.** En Importar, `leido` se recalcula solo con cada letra del texto. No hay que acordarse de actualizarlo.
- **Validar antes de confirmar.** Al restaurar, primero se revisa el archivo y después se pide la confirmación: no tiene sentido confirmar algo que va a fallar.

**Cómo hacerlo yo:** para agregar una sección a Más:

1. Escribe la lógica pura en `src/logica/` con su `.test.ts`, sin nada de pantalla (ejemplo: `pesoCorporal.ts`).
2. Crea `src/pantallas/mas/MiSeccion.svelte` con `let { base } = $props();` y lee la base con `await base.funcion()`.
3. Impórtala y ponla en `Mas.svelte`.
4. Agrega una prueba en `e2e/mas.spec.ts` que haga lo mismo que harías con el dedo.
5. Corre `npm run todo`.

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

## 28-12-2026 · v1: «Proponer» en modo fuerza usa el rango original

**Qué se hizo.** `listar_ejercicios` (`v1/db.py`) ahora entrega también `rep_min_config` y `rep_max_config`, y
«Proponer» (`v1/app.py`) los usa. Antes copiaba el rango de fuerza (3–6) y la línea propuesta no se podía cargar.

**El concepto detrás.** Un dato guardado y un dato calculado no son lo mismo, aunque se llamen igual.
- La tabla guarda el rango del ejercicio (8–12). La consulta lo reemplaza con un `CASE WHEN` si elegiste otro modo.
- Para sugerir la próxima sesión sirve el calculado; para proponer el ejercicio sirve el guardado.
- Si una consulta esconde el original, quien la usa no tiene cómo saberlo. Por eso se entregan los dos, con
  nombres distintos.

**Cómo hacerlo yo.**
1. Reproducir el error con el caso más chico: un ejercicio 8–12, cambiarlo a fuerza y mirar la línea.
2. Buscar de dónde sale el valor malo, desde la pantalla hacia atrás: `app.py`, después `listar_ejercicios`, después el SQL.
3. `CASE WHEN condicion THEN a ELSE b END` es un `if/else` dentro de un `SELECT`.
4. Escribir la prueba y comprobar que **falla** con el código viejo. Si pasa antes del arreglo, no prueba nada.
5. Después de cambiar la v1, correr `construir_web.py`: el teléfono usa la copia que está en `docs/`.

## 28-12-2026 · Gráfico del peso corporal en la v2 (reutilizar un componente)

**Qué se hizo.** En Más, debajo de Peso corporal, aparece la tarjeta «Evolución del peso» desde 2 registros. La
dibuja el mismo `Grafico.svelte` de Progreso.

**El concepto detrás.** Reutilizar un componente es como llamar a una función con otros argumentos.
- `Grafico` no sabe de ejercicios ni de peso corporal: solo recibe una lista de `{ fecha, valor }`. Por eso sirve
  para los dos casos. Quien lo usa convierte sus datos a esa forma.
- Lo único atado a Progreso era la palabra «sesión» del lector de pantalla. Se volvió un parámetro con valor por
  defecto (`nombrePunto = "sesión"`), igual que en Python: lo que ya funcionaba no hay que tocarlo.
- `puntos` es `$derived` del historial: al guardar o borrar, el gráfico se rehace solo.

**Cómo hacerlo yo.**
1. Convertir los datos: `historial.map(([f, valor]) => ({ fecha: f, valor }))`. En Python sería
   `[{"fecha": f, "valor": v} for f, v in historial]`.
2. Mostrarlo solo si hay 2 puntos o más, con `{#if puntos.length >= 2}`.
3. Ejercicio: en `PesoCorporal.svelte`, cambiar el 2 por un 3 y ver qué prueba falla y qué mensaje da.
