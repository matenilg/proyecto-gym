# Proyecto: Registro de entrenamiento con progresión (hipertrofia)

Primer proyecto de desarrollo de producto. Objetivo doble: aprender a construir un producto y tener algo que mostrar. Además, ser más ordenado y sistemático en el gym.

## Pregunta que responde la app

"¿Estoy progresando y qué hago en la próxima sesión?"

No es un clon de Hevy. La diferencia es la sugerencia explicable de la próxima sesión, con parámetros que citan su fuente.

## Perfil del usuario (para calibrar reglas)

- Unos 3 años entrenando, nivel intermedio bajo. Progresión lenta, no semanal.
- Peso corporal: 63,8 kg (registrar para seguir su evolución).
- PRs de referencia: banca 80 kg, sentadilla 80 kg, peso muerto 120 kg. Solo como referencia inicial del 1RM estimado, NO como carga de trabajo.
- Objetivo actual: hipertrofia.
- Sesiones de unos 80 minutos.
- Entrena 3 a 5 días por semana. Rutina:
  - 3 días: Upper, Lower, Músculos auxiliares.
  - 4 días: Upper, Lower, descanso, Upper, Lower.
  - 5 días: Upper, Lower, Músculos auxiliares, Upper, Lower.
- Durante las fiestas (dic 2026) entrena solo 2 días por semana. Esas semanas no sirven como línea base.

## Stack

v1: Python, SQLite y Streamlit (en el teléfono, con stlite). v2 (Fase 4, en construcción): TypeScript, Svelte y SQLite oficial en el navegador (OPFS), en la carpeta `v2/`. Explicar las decisiones y avanzar en pasos pequeños (el usuario sabe Python hasta clases y herencia, y SQL hasta HAVING).

## Cómo trabajamos: MVP primero, después se amplía

Se construye por fases. No se empieza una fase hasta que la anterior se use de verdad. Lo que no esté en la fase actual no se implementa, aunque parezca fácil.

### Fase 1: MVP (completa en código; falta el criterio de uso)

Objetivo: poder usarlo en el gym y que me diga qué hacer la próxima vez.

1. Registrar series: ejercicio, peso (kg), repeticiones y repeticiones en reserva (RIR).
2. Lista corta de ejercicios, solo los que hago (partir con 5 a 8 y crecer).
3. Sugerencia de la próxima sesión por ejercicio con doble progresión, modo hipertrofia, con pruebas. Incluye detección de estancamiento.
4. Un gráfico simple por ejercicio (peso y repeticiones en el tiempo).
5. Unidad de ingreso por ejercicio (ej. mancuernas en lb, barra en kg). Se guarda siempre en kg.
6. Usable en el teléfono Android (candidata: stlite) con botón para descargar un respaldo de los datos.

Criterio de "MVP terminado": lo uso en mis entrenamientos durante 2 semanas seguidas, sin volver a la nota del celular.

### Fase 2: mejoras sobre el MVP (completa el 26-12-2026; recomendaciones confirmadas por el usuario. Falta probarla en el teléfono antes de pasar a la Fase 3)

Se eligen según lo que falte al usar el MVP, no por adelantado.

- [x] Interruptor kg / lb general, escondido en «⚙️ Opciones» (barra lateral): solo cambia cómo se MUESTRAN los pesos; cada ejercicio se sigue ingresando en su unidad. Se guarda en la base (tabla `ajustes`): se mantiene al cerrar la app.
- [x] Filtro por tipo de día (Upper, Lower, Auxiliares, Todos) sobre el selector de ejercicios.
- [x] Hora de inicio y fin de sesión, automática: cada serie guarda su hora; inicio = primera serie del día, fin = última.
- [x] Registro del peso corporal.
- [x] Link a video de técnica por ejercicio. (38 links propuestos por Claude, pendientes de revisión).
- [x] Gráfico de 1RM estimado (Epley con reps + RIR, mejor serie de la sesión; poco preciso sobre ~10 reps).
- [x] Agregar ejercicios desde la app (opción C): formulario -> ejercicio provisional usable al tiro + botón «Proponer» (issue de GitHub). Hay 38 ejercicios oficiales.

## Regla de progresión (v1)

Doble progresión por ejercicio:

- Cada ejercicio tiene un rango de repeticiones y un incremento de peso propio (compuestos y aislados suben distinto).
- Se mantiene el peso y se busca sumar repeticiones.
- Cuando se llega al tope del rango en todas las series, con 1 a 3 repeticiones en reserva, se sugiere subir el peso el incremento mínimo.
- Si se llega al tope del rango pero con RIR 0, no se sube: se repite el peso hasta lograr el tope con RIR 1 o más.
- Si después de subir peso las repeticiones quedan bajo el mínimo del rango, se mantiene el peso una sesión más; si vuelve a pasar, se sugiere volver al peso anterior.
- Si no mejora en 3 a 4 sesiones seguidas del mismo ejercicio, se marca como estancado y se sugiere revisar sueño, comida y descanso, o bajar un poco el peso.
- La salida es una sugerencia, no una curva ideal. Se muestra la tendencia real, no una "progresión que se debería tener".

## Modos (diseño)

Un modo es solo configuración (datos), y hay una sola función de progresión que la lee. v1 incluye solo hipertrofia; agregar fuerza después es una fila nueva.

Parámetros iniciales del modo hipertrofia (PLACEHOLDERS, pendientes de verificar con fuente):

- Rango de repeticiones: 6 a 12. Cada ejercicio tiene su propio rango dentro de este (ej. 8 a 12).
- RIR objetivo: 1 a 3.
- Descanso sugerido: 2 a 3 min en compuestos, 1 a 2 min en aislados.

Cada parámetro debe citar su fuente en la app. Las reglas las escribe el usuario; no se usa IA para decidir.

## Fuentes y material

- Rutinas de Jeff Nippard: se usan para armar las rutinas propias y los rangos. NO se copian dentro de la app (derechos de autor). Pendiente: ver qué material tiene el usuario.
- Base de ejercicios: no armarla a mano. Evaluar bases abiertas (free-exercise-db, API de wger). Verificar licencia y traducir nombres antes de usarlas. Solo se cargan los ejercicios que el usuario hace.
- Videos: un link fijo por ejercicio, guardado en configuracion.py (Claude propuso la primera lista; yo los reviso). La app no busca videos sola.

## Pruebas

Escribir casos de prueba para la función de progresión, por ejemplo:

- 12, 12, 12 repeticiones con 2 en reserva: debe sugerir subir peso.
- 10, 9, 8 repeticiones en un rango de 8 a 12: debe mantener el peso.
- 3 a 4 sesiones sin mejora: debe marcar estancamiento.

### Fase 3 (hecha en código el 27-12-2026; falta probarla en el teléfono y responder las dudas)

Plan y diseño: ver `documentacion/planes/PLAN_FASE3.md`.

Descartados por ahora (27-12-2026, decisión del usuario): asistente con IA y más de un usuario. Si se retoman, el análisis está en `documentacion/planes/PLAN_FASE3.md`.

- [x] Temporizador de descanso (`temporizador.py`): parte solo al guardar una serie (3 min en compuestos y 2 min en aislados); −30 s / +30 s / Saltar; **solo vibra** al terminar (sin sonido); queda **fijo abajo** de la pantalla y la mantiene encendida.
- [x] Calentamiento sugerido (`calentamiento.py`): antes de la primera serie de un compuesto, 2 series al 40 % y 80 % del peso de trabajo. Cada una es un botón: al tocarlo queda ✅ y parte un descanso de 1 min entre ellas y de 1,5 min antes de la serie de trabajo.
- [x] Base de ejercicios grande (`base_ejercicios.py`): ejercicios de free-exercise-db (dominio público; 64 tras la limpieza del 27-12-2026), traducidos y **cargados directo** en el selector junto a tus 38, en orden alfabético y con las mismas categorías (grupo, tipo, equipo, rango y video). «Agregar ejercicio» quedó en ⚙️ Opciones, solo para crear uno a mano.
- [x] Modo fuerza (`configuracion.py`, `MODO_FUERZA`): 3–6 reps, RIR 1–3, descanso 3–5 min. Se elige por ejercicio en ⚙️ Opciones.

### Fase 4: Fornnido v2, que abra al instante (iniciada el 27-12-2026)

Plan completo: `documentacion/PLAN_FASE4.md`. Elegida la opción A (TypeScript, app web instalable): el usuario partió el plan sin elegir otra opción. Motivo: la v1 demora 10 a 15 s en abrir porque arranca Python en el navegador. La v1 sigue siendo la oficial hasta que la v2 la iguale.

- [x] 1. Medir cuánto abre cada una en el teléfono (30-12-2026): la v1 demora 10 a 15 s y la v2 abre al instante («altiro»), según el usuario. Objetivo de la Fase 4 cumplido.
- [x] 2. Proyecto `v2/` con Vite, TypeScript y Vitest (avisados antes de instalar). La app armada pesa 3 KB y en el PC carga en ~0,15 s.
- [x] 2b. Las 6 herramientas aprobadas por el usuario quedaron configuradas: Svelte, vite-plugin-pwa, Playwright, Capacitor (sin APK aún), Biome y GitHub Actions. `npm run todo` pasa completo.
- [x] Orden del proyecto (27-12-2026): la v1 pasó a `v1/`, los documentos a `documentacion/`; raíz limpia.
- [x] 3. Traducir la lógica con sus pruebas:
  - [x] `unidades`
  - [x] `progresion` (los 22 casos de la v1, más el redondeo igual a Python)
  - [x] `metricas` (1RM, peso corporal de referencia, hora y duración)
  - [x] `calentamiento` (más `equipo.ts`: tipos de equipo y saltos de peso)
  - [x] `importar_notas` (leer el texto; guardarlo va en el paso 4)
  - [x] base de ejercicios (filtrar, video, armar y validar; cargarla en la base va en el paso 4). Datos exportados a JSON.
- [x] 4. Capa de datos (27-12-2026): SQLite oficial (`@sqlite.org/sqlite-wasm`, VFS opfs-sahpool) en un worker.
  - `bd.ts` (todo `db.py`), `carga.ts` (configuración, base, importar notas), `respaldo.ts`, `trabajador.ts`, `cliente.ts`. 47 pruebas de base de datos y 6 en navegador.
  - Probado de ida y vuelta: un respaldo hecho con la v1 entra a la v2, sobrevive a recargar, y el que descarga la v2 lo abre la v1 sin errores (5 series, peso corporal, integridad ok).
  - La página de la v2 muestra el estado de la base y los botones de respaldo. No escribe datos de prueba, porque en el teléfono serían tus datos reales.
  - Pendiente (lo hace el usuario): probar la v2 en el teléfono cuando esté publicada (paso 6).
- [x] 5. Pantallas (boceto aprobado el 27-12-2026: pestañas Registrar / Progreso / Más, buscador de ejercicios, botones −/+, fechas con año).
  - [x] Registrar con la sugerencia: filtro del día (se recuerda), buscador sin tildes, último ejercicio usado, sugerencia con «Última vez» y año, formulario −/+ (salta según el equipo), unidad kg/lb por ejercicio, RIR 0–4+, series del día, borrar la última, hora de la sesión, aviso de día atrasado. Más: «Mostrar pesos en» y respaldo.
  - [x] Calentamiento (series tocables antes de la primera serie, 60/90 s de descanso) y temporizador fijo abajo: vibra al terminar (una vez), −30/+30/Saltar, sobrevive a recargar, pantalla encendida mientras corre.
  - [x] Progreso (28-12-2026): peso (o lastre), repeticiones totales y 1RM estimado por ejercicio, en tres gráficos separados; al tocar un punto se ven la fecha con año y el valor; «Ver como tabla». Desde 2 sesiones.
  - [x] Más (28-12-2026): peso corporal, importar desde notas, opciones del ejercicio (salto y modo), agregar / proponer / borrar ejercicios provisionales, y confirmación al restaurar un respaldo.
  - [x] Gráfico del peso corporal en Más (28-12-2026): tarjeta «Evolución del peso», con el mismo componente de Progreso (`Grafico.svelte`). Desde 2 registros.
  Incluye, de la lógica: `filtrar_ejercicios` (por tipo de día) y proponer ejercicios por GitHub (`linea_configuracion`, `url_propuesta`, `normalizar_video`).
- [x] 6. Uso sin internet y publicación en `/v2` (30-12-2026). `npm run publicar` arma la app en `docs/v2/` (como la v1, sin cambiar GitHub Pages). Se llama «Fornnido v2» mientras conviva con la v1. Las pruebas en navegador sirven la app en `/v2/`, y `sin_internet.spec.ts` comprueba que abre sin red (falla si se bloquea el service worker). El service worker de la v1 ya no atiende `v2/`. Probadas las dos juntas desde `docs/`: cada una con su caché y las dos abren sin internet.
  - Probado en el teléfono (30-12-2026): la v2 funciona y abre al instante. Pendiente (usuario): abrirla en modo avión y restaurar un respaldo de la v1 (es la migración del paso 7).
  - Visto en el teléfono (30-12-2026): con la v1 instalada, Android abría `/v2/` dentro de la app de la v1 (su alcance era toda la carpeta), y no ofrecía instalar la v2. Arreglo aprobado por el usuario: el manifiesto de la v1 ahora tiene `scope` y `start_url` en `./index.html`, e `id` en `/proyecto-gym/` (su identidad de siempre: no hay que reinstalarla). Su service worker, sin internet, usa la copia de `./` si le piden `index.html`, y al revés. Chrome aplica el manifiesto nuevo a la app instalada al abrirla (puede tardar hasta un día). Pendiente (usuario): abrir la v1 con internet unas veces y comprobar que `/v2/` ya no se abre dentro de ella.
- [ ] 7. Probar en el gym, pasar los datos y retirar la v1.
  - [x] Traer los datos de la v1 sin archivo (30-12-2026, pedido por el usuario): botón «📲 Traer datos de la v1» en Más > Respaldo. Lee la base que stlite deja en IndexedDB (`/mnt` > `FILE_DATA` > `/mnt/gym.db`, el mismo dominio), muestra cuántas series trae y la última fecha, y usa la misma confirmación y restauración que un respaldo (con copia de lo que había). Probado con la v1 real: una serie guardada en la v1 llegó a la v2. El respaldo manual sigue disponible.
  - [x] Datos migrados en el teléfono (30-12-2026): el usuario trajo sus datos de la v1 a la v2 y se ven bien. Desde ahora se registra solo en la v2.
  - [ ] Usar la v2 en el gym unas sesiones (con modo avión al menos una vez, y el temporizador: vibración, pantalla encendida, teléfono bloqueado).
  - [ ] Retirar la v1: la v2 vuelve a llamarse «Fornnido», y se decide qué pasa con la dirección de la v1 (la raíz de la página). Al retirarla, la v2 vuelve a llamarse «Fornnido» (`vite.config.ts`).

## Pendientes

- [ ] Cargar la rutina real (ejercicios por sesión, series, repeticiones, cargas de trabajo actuales).
- [ ] Registrar entrenamientos en una nota del celular desde ya, para tener datos reales (formato fijo, ej. `Banca 60x10@2, 60x9@2`).
- [x] Paso 0: Python 3.12 y Git instalados; repositorio git, `.gitignore`, entorno virtual `.venv` y librerías (`requirements.txt`).
- [x] Paso 0: git configurado como Matenilg (correo noreply de GitHub) y primer commit.
- [x] Paso 0: repositorio conectado a GitHub (https://github.com/matenilg/proyecto-gym, público).
- [x] Prueba de stlite en el Android: el dato se mantiene al cerrar Chrome. App en https://matenilg.github.io/proyecto-gym/
- [x] Paso 1: función de progresión (`progresion.py`) con 14 pruebas que pasan (`tests/test_progresion.py`).
- [x] Paso 2: base de datos (`db.py`) con tablas modos, ejercicios, sesiones y series; 10 pruebas (`tests/test_db.py`). Total: 24 pruebas pasan.
- [x] Paso 3: `configuracion.py` (modo + 8 ejercicios reales), `datos_ejemplo.py` (escenarios inventados en `ejemplo.db`) y `unidades.py`. Total: 40 pruebas pasan.
- [x] Paso 4: pantalla de Streamlit para registrar series (`app.py`), con selector kg/lb por ejercicio. Total: 53 pruebas pasan.
- [x] Paso 6: gráfico de progreso por ejercicio (peso y repeticiones totales, dos gráficos separados) con opción de ver como tabla. Total: 65 pruebas pasan.
- [x] Respaldo: botón para descargar la base y para restaurarla desde un archivo (`respaldo.py`). Total: 71 pruebas pasan.
- [x] Versión para el teléfono armada: `construir_web.py` genera `docs/index.html` con la app completa (bases en /mnt). Total: 75 pruebas pasan.
- [x] App del teléfono publicada en https://matenilg.github.io/proyecto-gym/ (reemplaza la prueba del contador).
- [x] Importar desde notas: se pega el texto de la nota en la app (sin archivos). Total: 95 pruebas pasan.
- [x] 38 ejercicios cargados (los 8 iniciales + 30 revisados por el usuario), ordenados por grupo en `configuracion.py`.
- [x] Fase 2: filtro por tipo de día. Grupo guardado en la base (migración automática). Total: 111 pruebas pasan.
- [x] Fase 2: peso corporal (registro + gráfico) y 1RM estimado por ejercicio. Total: 130 pruebas pasan.
- [ ] Revisar los 38 videos de técnica en configuracion.py (`VIDEOS`) y cambiar los que no sirvan.
- [x] App instalable «Fornnido» (adelantada de la Fase 3 por decisión del usuario, 26-12-2026): manifiesto, íconos (normal y adaptable), tema oscuro de la forja (.streamlit/config.toml, también en el PC) y service worker para abrir sin internet. Total: 183 pruebas pasan.
- [x] Fornnido instalada en el teléfono y verificada en modo avión: abre bien (26-12-2026). Sin internet funciona todo salvo «Proponer» (GitHub) y «Ver técnica» (YouTube).
- [x] Fase 2 completa en código: hora de la sesión, agregar ejercicios (provisional + propuesta) y fecha local en el teléfono. Total: 170 pruebas pasan.
- [ ] Aceptar o rechazar ejercicios propuestos: pedirle a Claude «revisa las propuestas» (lee los issues abiertos de GitHub). Solo se consideran issues abiertos por Matenilg, y la línea se revisa antes de pegarla (el repositorio es público: cualquiera podría abrir uno).
- [ ] Probar en el teléfono: registrar, respaldo e importar desde notas.
- [x] Revisión visual de todas las pantallas en tamaño de teléfono (27-12-2026, con datos de ejemplo): hallazgos en la lista «Revisión del 27-12-2026».
- [x] Editar el incremento de un ejercicio desde la app (hoy se edita en `configuracion.py`); útil al cambiar de gym.
- [x] Paso 5: sugerencia y "última vez" en la pantalla; el motivo sale en la unidad del ejercicio; se muestran descanso y fuente del modo. Total: 63 pruebas pasan.
- [x] Fuentes del modo hipertrofia revisadas por el usuario y cargadas en la app (ver FUENTES.md).
- [x] Revisar: bajar de peso cuenta como "sin mejora", así que después de bajar podría marcarse estancamiento antes de tiempo.
- [x] Medir carga en el teléfono: menos de 15 s. Aceptable (se abre al llegar al gym y se deja abierta).
- [ ] Revisar incrementos al cambiarse de gym.
- [x] Nube: `nube/preparar.sh` funciona de principio a fin con el Chromium que ya trae la máquina (28-12-2026).
- [x] Nube: el entorno «proyecto-gym» corre `nube/preparar.sh` solo; comprobado en una sesión nueva (28-12-2026).
- [ ] Fase 3, por probar en el teléfono:
  - El temporizador vibra al llegar a 0 y se ve fijo abajo.
  - La pantalla no se apaga durante el descanso.
  - Qué pasa si bloqueas el teléfono a mitad del descanso.
- [ ] Fase 3, por revisar: fuentes 5 a 8 de `documentacion/FUENTES.md` (modo fuerza y calentamiento), marcar ✔.
- [ ] Fase 3, revisar traducciones de la base grande si alguna suena rara. Se corrigen en `herramientas/generar_base_ejercicios.py` y se vuelve a generar.
- [ ] Idea (otra fase): avisar con una notificación aunque la app esté en segundo plano (necesita permisos de notificación y el service worker).
- [ ] Detalle v1 (visto el 30-12-2026, no es nuevo): en la primerísima visita, la página de la v1 no queda guardada (el service worker aún no la atiende). Sin internet abre recién después de una segunda visita con señal. No afecta a quien ya la tiene instalada, y la v1 se retira en el paso 7.
- [ ] Detalle: al guardar la primera serie, los botones del calentamiento siguen visibles hasta la siguiente acción.
- [x] La app abre en el último ejercicio que usaste (guardado en `ajustes`; si el filtro del día lo esconde, parte en el primero).
- [ ] Revisar: los ejercicios de la base con peso corporal (abdominales, planchas) suman el peso corporal al 1RM, igual que dominadas y fondos. No afecta la progresión, solo ese gráfico.
- [x] Revisión del 27-12-2026, corregido (aprobado por el usuario):
  - Error: el nombre del archivo de respaldo usaba la fecha en UTC (en el teléfono, después de las 21:00 salía la de mañana). Ahora usa la fecha local.
  - Error: un nombre con comillas (ej. Press "Arnold") rompía la línea de la propuesta. Ahora el texto se escapa con `json.dumps`.
  - Error: tras «Bajar», las reps prellenadas quedaban bajo el mínimo. Ahora parten en el mínimo, al subir y al bajar.
  - Reps prellenadas: la PRIMERA serie de la vez anterior (la más fresca), no la última. Regla `repeticiones_iniciales` en `progresion.py`, con pruebas.
  - Gráficos con Altair (`graficos.py`): eje ajustado a los datos, fechas dd/mm (máximo 4 rótulos), línea lava con puntos y detalle al tocar un punto.
  - Texto del modo en una línea; el tipo y la fuente quedan en el ícono (?).
  - Aviso de estancamiento sin la palabra repetida.
- [x] Service worker de la v1 (28-12-2026): al actualizarse borra solo sus propios cachés. Antes borraba también los de la v2, que no abría sin internet hasta volver a abrirla con conexión. Reproducido y corregido en Chromium. Debe estar en `main` antes de publicar la v2 (paso 6).
- [x] «Proponer» en la v1 (28-12-2026): un ejercicio provisional en modo fuerza se propone con su rango original (ej. 8–12) y no con el de fuerza (3–6), que impedía abrir la v1 al pegarlo en `configuracion.py`. La propuesta no dice que está en fuerza, pero ese modo sigue guardado en el teléfono al aceptarlo. Total: 244 pruebas pasan.
- [ ] Mejoras chicas de la revisión del 27-12-2026 que quedaron sin hacer (opcionales):
  - Importar notas: sugerir el nombre parecido si uno no existe («¿Quisiste decir…?»).
  - Agregar ejercicio: mostrar «Mancuernas» solo si el equipo es Mancuernas (hoy se ve siempre por una limitación de los formularios).
  - Service worker: ligar el nombre del caché a la versión de stlite, para borrar archivos viejos al actualizar.
  - El respaldo se arma en cada ejecución de la app: se volverá lento cuando la base crezca.

## Decisiones tomadas

- **Fase 4 (27-12-2026):**
  - v2 en TypeScript en la carpeta `v2/`, sin tocar la v1.
  - Nombres en español en camelCase (`sugerirProximaSesion`), la costumbre de TypeScript. En Python siguen en snake_case. Mismo criterio de idioma, distinta convención de cada lenguaje.
  - `redondear()` copia el `round()` de Python (empates al par) para que la v2 dé los mismos números que la v1.
  - TypeScript 6.0 en vez de 7: `svelte-check` solo tiene soporte experimental de la 7. Se cambia cuando sea estable.
  - Biome no ve el uso de variables en el HTML de los `.svelte`: ahí se apagan 4 reglas, que `svelte-check` ya cubre.
  - Playwright usa el Edge instalado en el PC (no descarga otro navegador); en GitHub Actions usa Chromium.
  - En la nube de Claude, Playwright usa el Chromium que ya trae la máquina (`/opt/pw-browsers/chromium`), porque su red bloquea la descarga (28-12-2026). No es la versión exacta que pide Playwright: GitHub Actions, que sí usa la exacta, es la prueba definitiva.
  - Capacitor: identificador de la app `io.github.matenilg.fornnido`. Una vez publicado en Android no se cambia.
  - GitHub Actions solo prueba (v1 y v2). Cómo publicar la v2 se decide en el paso 6.
  - `equipo.ts`: los nombres de equipo ("Barra", "Mancuernas", ...) y de tipo ("compuesto", "aislado") son tipos cerrados: un nombre mal escrito es error al revisar tipos, no un bug silencioso.
  - `horaLocal` de la v1 pasa a ser `fechaYHoraLocal`: en JavaScript el navegador ya sabe la zona horaria, así que por defecto la usa. El desfase manual queda solo para las pruebas.
  - Los datos de la v1 (tus 38 ejercicios, modos, grupos por día y la base de 64) pasan a la v2 como JSON con `v1/herramientas/exportar_a_v2.py`. `configuracion.py` sigue siendo la fuente de verdad mientras exista la v1, y una prueba de la v1 falla si los JSON quedan desactualizados. Al retirar la v1, los JSON pasan a ser la fuente.
  - `textos.ts` junta las funciones para comparar nombres sin tildes (`clave`, `normalizar`), que en la v1 estaban repetidas en dos archivos.
  - **Publicación de la v2 (30-12-2026, propuesta de Claude; el usuario pidió empezar sin elegir otra):** se arma en `docs/v2/` y se sube con el commit, igual que la v1 (opción A). Se descartó publicar con un GitHub Action porque cambia cómo GitHub Pages publica `docs/`, incluida la v1. Mientras convivan, la v2 se llama «Fornnido v2», para no tener dos íconos iguales.
  - **Web primero, APK al final (decisión del usuario, 27-12-2026):** primero la app web instalable (actualizaciones automáticas, se prueba al instante). Cuando funcione, la APK con Capacitor y el mismo código; su ventaja principal es el aviso del temporizador con la pantalla bloqueada.
  - **SQLite: opción 1, la oficial `@sqlite.org/sqlite-wasm` con VFS "opfs-sahpool" (decisión del usuario, 27-12-2026).** La mantiene el equipo de SQLite, guarda cada cambio al instante como archivo en el almacenamiento privado del navegador (OPFS) y no requiere encabezados especiales (GitHub Pages no los permite). Limitación: una sola pestaña a la vez; la app lo avisa. Descartadas: sql.js (la base vive en memoria y hay que copiarla entera tras cada cambio), wa-sqlite (no es oficial, y sus ventajas no hacen falta) y Capacitor SQLite (solo sirve en la APK).
  - Toda la base corre dentro de un worker (OPFS solo existe ahí). `bd.ts` tiene las funciones sincrónicas, como `db.py`. La pantalla las llama con `await base.listarEjercicios()` a través de `cliente.ts`. Las pruebas usan las mismas funciones con una base en memoria en Node.
  - La app pide al navegador almacenamiento persistente para que no borre los datos si falta espacio. El respaldo sigue siendo el seguro.
  - El respaldo se llama igual que en la v1 (`gym_respaldo_AAAA-MM-DD.db`). Antes de restaurar se guarda una copia de lo que había (`fornnido.antes_de_restaurar.db`, dentro del navegador).
  - Fechas: se guardan siempre completas (`2026-12-27`), así que nada se sobrescribe de un año a otro. Desde la v2 se muestran con año (27/12/2026) en la cabecera, en «Última vez» y en el aviso de día atrasado (pedido del usuario).
  - Registrar: el formulario solo aparece cuando los datos son del ejercicio elegido. Así, al cambiar de ejercicio, nunca se guarda una serie en el anterior (error real que encontraron las pruebas en navegador).
  - El filtro del día se recuerda (ajuste `tipo_dia`); en la v1 no se recordaba. Los ajustes `ultimo_ejercicio` y `vista_unidad` usan los mismos nombres y textos que la v1.
  - Temporizador (v2): +30 s después de terminar suma desde ahora (30 s más). En la v1 sumaba desde que terminó y daba menos. Se guarda en `fornnido_v2_descanso`, separado de la v1.
  - Base de ejercicios limpia (27-12-2026, lista revisada por el usuario): de 387 a **64** (102 con tus 38). Un ejercicio por movimiento y equipo; salen duplicados, variantes y lo poco común, que se agregan a mano si hacen falta. Nombres sin paréntesis («Pec deck», «Chin-up», «Dead bug»); «Crunch en el suelo» para no chocar con tu «Crunch en polea» al importar notas; «Press francés con barra Z». La lista está en `QUEDAN` de `v1/herramientas/generar_base_ejercicios.py`.
  - Al cambiar la base, los ejercicios que salieron se **borran con sus series** (opción B, elegida por el usuario). Nunca se tocan tus 38 ni los provisionales. Por eso: descargar un respaldo antes de abrir una versión con base nueva.
  - Selector de ejercicio propio en la v1 (`selector.py`, componente de Streamlit como el temporizador): un solo control que se toca, se escribe y filtra mientras escribes ignorando tildes; Enter elige el primero. Reemplaza al desplegable de Streamlit, cuyo buscador no ignora tildes y no se puede cambiar. La v2 ya funcionaba así.
  - «Press militar con barra» pasa a «Press militar» (mismo salto de barra), para distinguirlo de «Press militar en máquina».
  - «Pájaros» pasan a llamarse *reverse fly* (en máquina, con mancuernas, en polea). Los cambios de nombre van en `RENOMBRADOS` (`v1/configuracion.py`): al abrir, la app renombra el ejercicio guardado y conserva su id, series y ajustes, sin dejar el nombre viejo sobrando.
  - Nube de Claude (claude.ai/code, 27-12-2026): se usa solo para **ensamblar** pendientes ya definidos; las decisiones y el diseño se conversan en el PC. Los aprendizajes de la nube van a un buzón (`nube/aprendizajes_pendientes.md`) que el PC pasa a `Aprendizajes.md` y borra. Como el repositorio es público y el historial guarda todo, el buzón lleva solo contenido técnico. La memoria de Claude no pasa por el buzón. La nube trabaja en ramas; yo las junto desde el PC.
  - Pantalla Más de la v2 (decisión del usuario, 28-12-2026): las opciones del ejercicio van en Más y no en Registrar, para no cargar la pantalla que se usa entre series. Tienen su propio buscador, que parte en el último ejercicio usado; elegir otro ahí no cambia el de Registrar. El gráfico del peso corporal usa el mismo componente que Progreso: muestra todos los registros, siempre en kg, y no tiene vista de tabla porque Más ya es larga (el detalle al tocar da cada valor).
  - Restaurar en la v2 revisa el archivo y exige marcar una confirmación, como la v1.
  - Orden de carpetas: `v1/` (todo lo de Python), `v2/`, `docs/` (lo publica GitHub Pages; el nombre no se puede cambiar) y `documentacion/` (fuentes y planes). En la raíz quedan solo PROYECTO, README, CLAUDE y Aprendizajes. Al retirar la v1 se borra `v1/` completa.
  - En el PC, `gym.db` vive en `v1/` y la app se abre desde ahí (`cd v1`). En el teléfono no cambió nada: `docs/index.html` salió idéntico tras la mudanza.
  - Cachés de la v1 y la v2 (28-12-2026, decisión del usuario): comparten dominio, así que la v1 solo borra los que empiezan con `fornnido-v1`. El nombre del caché no cambia, para no descargar todo de nuevo; ligarlo a la versión de stlite queda para cuando se actualice stlite.
  - Gráficos de la v2 (decisión del usuario, 28-12-2026): SVG propio (`Grafico.svelte` + `logica/graficos.ts`), sin librería: son líneas simples con pocos puntos. Descartada: uPlot.
  - Progreso abre en el último ejercicio registrado, pero lo que se elige ahí (ejercicio y filtro del día) no se guarda: mirar el progreso de otro ejercicio no cambia el que estás registrando.

- **Fase 3 (27-12-2026):**
  - Temporizador en JavaScript (componente v2 de Streamlit, sin iframe), con la hora de término guardada en el teléfono. Parte en el **mínimo** del descanso del modo. Se probó en el PC y en la versión stlite.
  - Modo por ejercicio: `modo_propio_id` elegido en la app manda sobre configuracion.py, igual que el salto. Al elegir otro modo, el rango de reps es el de ese modo.
  - Base grande: solo equipo de gimnasio. Traducción hecha a mano, en una lista que se puede revisar. El video es un **link de búsqueda** en YouTube, no un video puntual: no se inventan links que nadie revisó.
  - Calentamiento: solo en compuestos; la barra olímpica pesa 20 kg (supuesto).
  - Cambios del usuario: sin pitido (solo vibración); descanso de 3 min en compuestos y 2 en aislados; temporizador fijo abajo; descanso entre series de calentamiento (1 min y 1,5 min, convención).
  - Base cargada directo (decisión del usuario): todos en orden alfabético con las mismas categorías. Se carga solo cuando cambia su `VERSION` (no en cada apertura). Se dejan fuera 23 ejercicios que son el mismo que uno de tus 38 con otro nombre (`EQUIVALE_A_TUYO` en el generador). Columna `de_base`: si un nombre corto de las notas calza con varios, el importador prefiere el tuyo.

- Primer proyecto: app de gym (descartados por ahora: buscador de colegios y recomendador de builds de LoL).
- Todo el cálculo vive dentro de la app, en Python.
- Un solo modo (hipertrofia) en el MVP, con estructura lista para más.
- Se construye por fases: MVP, luego mejoras según el uso real, luego lo demás.
- Doble progresión confirmada: primero subir repeticiones; al llegar al tope del rango, subir peso, las repeticiones bajan y se repite el ciclo. "Mejorar" = más peso, o mismo peso con más repeticiones.
- Mancuernas: se anota el peso de una. Cada ejercicio indica si usa 1 o 2 mancuernas (factor x2 interno, para volumen y 1RM).
- Dominadas y fondos: se anota solo el lastre.
- Incrementos del gym actual: mancuernas de 5 lb en 5 lb; barra mínimo +5 kg (discos de 5 kg y un par de 2,5 kg). Son configuración por ejercicio, porque va a cambiar de gym.
- Solo se registran series efectivas, no el calentamiento.
- Uso personal, no comercial: no se revisan licencias de bases de ejercicios. Igual no se publica material de Jeff Nippard en un repositorio público.
- No se usan agentes por rol (entrenador, usuario, etc.): las reglas las decide el usuario. Se piden revisiones puntuales desde un punto de vista cuando haga falta.
- Teléfono Android. Se programa con Streamlit normal en el PC y se usa stlite (1.16.0, trae Streamlit 1.69.0, igual que el PC) publicado en GitHub Pages desde `docs/`. Probado: SQLite en `/mnt` persiste al cerrar el navegador.
- Los datos viven en el navegador de cada dispositivo: el PC y el teléfono no se sincronizan. Por eso hace falta el botón de respaldo.
- Detección de estancamiento va en Fase 1 (es parte de la regla y de las pruebas).
- Unidad de ingreso por ejercicio en Fase 1.
- Estancamiento = 4 sesiones seguidas del mismo ejercicio sin mejorar respecto a la sesión anterior (se necesitan 5 sesiones de historial).
- "Bajo el mínimo" se mide solo con la primera serie (las siguientes bajan por fatiga; con saltos de 5 kg en barra, 8/7/6 es normal).
- Tope del rango con RIR 4 o más también sube (el peso quedó liviano).
- Orden de las reglas: subir > bajo el mínimo > estancado > tope con RIR 0 > mantener.
- Peso de una sesión = el más alto de sus series (se asume el mismo peso en todas).
- Series y sugerencias se representan con `dataclass`.
- Base de datos: tablas `modos`, `ejercicios`, `sesiones` (fecha) y `series`. La sesión es una tabla aparte porque en Fase 2 lleva tipo y horas.
- Las funciones de `db.py` reciben la conexión como parámetro (misma función en PC, teléfono y pruebas). Las pruebas usan base en memoria.
- El rango de un ejercicio debe quedar dentro del rango de su modo (se valida al agregarlo).
- `mancuernas` por ejercicio: 0 (barra/máquina/peso corporal), 1 o 2.
- La configuración real (modo y ejercicios) vive en `configuracion.py`, separada de los datos de ejemplo. Recargarla actualiza sin duplicar (`guardar_modo` / `guardar_ejercicio` usan `ON CONFLICT ... DO UPDATE`), así cambiar de gym es editar ese archivo.
- Pantalla de registro: la sesión se crea sola al guardar la primera serie del día; el formulario se prellena con la última serie del ejercicio; RIR con botones 0 a 4+ (4+ se guarda como 4); botón para borrar la última serie; en la barra lateral se elige base "Real" (`gym.db`) o "Ejemplo" (`ejemplo.db`).
- Selector kg/lb por ejercicio en la pantalla (para cambiar de gym fácil): lo elegido se recuerda en la base. La unidad de `configuracion.py` es solo la inicial; recargar la configuración no la pisa. El incremento no cambia con el selector.
- La sugerencia de un día se calcula con las sesiones ANTERIORES a esa fecha (las series que ya hiciste hoy no la cambian a mitad de entrenamiento).
- El peso del formulario se prellena: con la última serie de hoy si ya hay; si no, con el peso sugerido.
- Las keys de los widgets incluyen la base (Real/Ejemplo) para que sus valores no se mezclen.
- Gráfico: dos gráficos separados (peso en la unidad del ejercicio; repeticiones totales por sesión), nunca uno con dos ejes. Aparece desde 2 sesiones. Dentro de un desplegable para no alargar la pantalla en el gym.
- Respaldo en la barra lateral. Restaurar exige marcar una confirmación, valida que el archivo sea una base de esta app y guarda antes una copia de la base actual (`.antes_de_restaurar`).
- Teléfono: `construir_web.py` copia los módulos de la app dentro de `docs/index.html` (como texto JSON). Se rearma y se publica cada vez que cambia el código. En stlite las bases van en /mnt (`db.carpeta_de_datos`).
- Al subir de peso, las repeticiones del formulario parten del mínimo del rango; si no, de la última serie.
- Bajar de peso reinicia el conteo de estancamiento (es una decisión, no falta de progreso).
- En el teléfono no aparece la base "Ejemplo": solo la real.
- MuscleWiki: el link por ejercicio (Fase 2) puede ser a su página, sin API. La API va en Fase 3 y tiene un problema: en stlite la clave quedaría pública en docs/index.html.
- Importar notas: formato `peso x reps` con RIR opcional `@N` (si falta se asume 2), una línea de fecha `dd/mm` antes de cada día, `x3` para series repetidas. Hay vista previa; si hay errores no deja importar; no duplica un ejercicio que ya tiene series ese día.
- Base de ejercicios automática (wger / free-exercise-db / MuscleWiki): queda para Fase 3. En Fase 2, formulario en la app para agregar un ejercicio.
- Clasificación: cada EJERCICIO tiene un grupo fijo (push, pull, legs, core), guardado en la base. El tipo de día NO se guarda: es solo un filtro de pantalla. Upper = push + pull + core; Lower = legs + core; Auxiliares y Todos = todos. Al abrir, "Todos". Orden: por grupo y luego alfabético.
- 1RM estimado: Epley con reps + RIR (Epley supone series al fallo), mejor serie de cada sesión. Dos mancuernas: peso total (x2). Pull-up y fondos (`suma_peso_corporal`): peso corporal + lastre, con el último peso corporal registrado antes de esa fecha (si no hay, el primero). Se muestra en la unidad del ejercicio.
- Peso corporal: OPCIONAL y ocasional (no se pide por sesión). En kg, un registro por día, en la barra lateral con su propia fecha (no la de la sesión); el campo se prellena con el último peso. No se importa desde notas ni se carga un valor inicial: se ingresa desde la app. Confirmado por el usuario junto con las 9 recomendaciones de peso corporal y 1RM.
- Videos de técnica: diccionario `VIDEOS` en configuracion.py (nombre -> link), aparte de `EJERCICIOS` para editarlo fácil; columna `video` en la base; botón "▶️ Ver técnica" bajo el rango del ejercicio. Los links los eligió Claude desde búsquedas en YouTube (en español; "Pájaros en máquina" en inglés): el usuario los revisa y cambia a mano.
- Agregar ejercicios (opción C, elegida por el usuario): desde la app se crean PROVISIONALES (columna `provisional`, marca 🆕) y se usan al tiro. «Proponer» abre un issue de GitHub ya escrito (sin claves en la página). Aceptar = pegar la línea en configuracion.py: como se guarda por nombre, el provisional pasa a oficial y conserva sus series. Rechazar = cerrar el issue y borrarlo en la app (borra también sus series, con confirmación). El incremento sale del equipo elegido (barra, mancuernas, polea/máquina, lastre).
- Hora de la sesión: cada serie guarda 'HH:MM' local solo si es del día de hoy (no al completar días pasados ni al importar notas). Se muestra «⏱️ Sesión: 18:05 – 19:17 · 1 h 12 min».
- Fecha y hora local: en el teléfono Python corre con reloj UTC; se usa el desfase del navegador (`st.context.timezone_offset`). Sin esto, después de las 21:00 en Chile la fecha por defecto sería la de mañana.
- Issues de GitHub públicos: aceptado por el usuario. Riesgo bajo (solo nombres de ejercicios). Resguardo: Claude solo considera issues de Matenilg y nunca pega código de un issue sin revisarlo.
- Incrementos (saltos): por defecto en configuracion.py (una línea por equipo). Se pueden ajustar por ejercicio en «⚙️ Opciones» (escondido); el ajuste (columna `incremento_propio`) tiene prioridad sobre configuracion.py, que no lo pisa al abrir la app. «Volver al de configuracion.py» lo quita. Decisión del usuario: ejercicios nuevos y existentes, en un lugar poco visible.
- App instalable en el teléfono (opción A, elegida por el usuario el 26-12-2026): manifiesto (nombre, ícono, colores) para «Instalar app» con pantalla completa, y guardado de la app en el teléfono para abrirla sin internet. Sin APK ni app nativa (B y C descartadas: mucho trabajo para casi lo mismo; la carga de ~15 s no cambia). Diseño elegido (26-12-2026), inspirado en Ornn, el dios de la forja: ícono B, martillo sobre yunque con chispas, en bronce sobre fondo de brasa (diseño propio, no arte oficial). Paleta: carbón #1C1410 (fondos), bronce #C8843E (detalles), lava #E8590C (botones y selecciones), brasa #FFD27A (brillos). Nombre: «Fornnido» (fornido + Ornn), elegido el 26-12-2026; cabe completo bajo el ícono.
- App instalable, cómo funciona: el service worker usa «primero internet» para los archivos propios (siempre la última versión; si no hay señal o tarda más de 4 s, la copia guardada) y «primero guardado» para stlite y Python del CDN (sus links incluyen la versión, nunca cambian). Requiere abrir la app una vez con internet DESPUÉS de instalarla para que quede todo guardado. Verificado en el teléfono: abre en modo avión (26-12-2026).
- Avisos «info» en bronce (theme.blueColor) para que combinen con la paleta.
- Migraciones: `db.migrar` agrega columnas nuevas a bases existentes (`ALTER TABLE`) sin tocar los datos; corre siempre al abrir la app.
- Los 8 ejercicios iniciales van primero y en su orden en `configuracion.py`: sus id (1 a 8) ya existen en bases creadas.
- Ejercicios iniciales (8): Press de banca 6–10 barra +5 kg; Remo 6–10 barra +5 kg; Pull-up 6–10 lastre +2,5 kg; Sentadilla búlgara 10–12 2 mancuernas +5 lb; Pull over, Elevaciones laterales y Curl bayesiano 10–12 polea +10 lb; Extensión de cuádriceps 10–12 máquina +10 lb. Poleas y máquinas en lb.
- Librerías: `streamlit` (interfaz) y `pytest` (pruebas), con versión fija en `requirements.txt` para que el PC y el teléfono usen las mismas.
- No se escriben archivos de investigación por ejercicio: los datos de cada ejercicio son configuración. Solo un `FUENTES.md` con la fuente de cada parámetro del modo.
