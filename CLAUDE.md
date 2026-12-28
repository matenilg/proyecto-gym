# CLAUDE.md

## Al empezar cada sesión

0. En el PC: trae los cambios de GitHub (`git pull`). Si existe `nube/aprendizajes_pendientes.md`, agrega sus entradas al final de `Aprendizajes.md`, borra el buzón y haz un commit. Después avísame qué se hizo en la nube.
1. Lee `PROYECTO.md`: tiene el objetivo, el alcance de la v1, las decisiones y los pendientes.
2. Si algo del código contradice `PROYECTO.md`, avísame antes de cambiar nada.
3. Al terminar una tarea, actualiza los pendientes y las decisiones de `PROYECTO.md`.
4. Si se crea, mueve o borra un archivo o carpeta, actualiza el mapa de carpetas en `README.md`.
5. Al terminar una tarea, agrega una entrada en `Aprendizajes.md` (qué se hizo, el concepto detrás y cómo hacerlo yo). Ese archivo no se sube a GitHub.

## Sesiones en la nube (claude.ai/code)

Estás en la nube si `Aprendizajes.md` no existe (no se sube a GitHub). Ahí:

- Solo haces tareas que ya están como pendientes en `PROYECTO.md`, de la fase actual. No abres temas nuevos.
- Si surge una decisión (diseño, opciones, algo que no está definido), pregúntame y espera. No decidas solo.
- El plan corto antes de programar se mantiene, igual que en el PC.
- La entrada de aprendizaje va al final de `nube/aprendizajes_pendientes.md` (créalo si no existe), con el mismo formato que `Aprendizajes.md`. El repositorio es público y el historial guarda todo: **solo contenido técnico**, nada personal.
- `PROYECTO.md` y `README.md` se actualizan igual que en el PC.
- Python está en `.venv/bin/python` (en el PC es `.venv\Scripts\python.exe`). Las pruebas en navegador usan Chromium.
- Trabaja en una rama y súbela. No la juntes con `main`: eso lo reviso yo desde el PC.

## Sobre mí

- Es mi primer proyecto. Sé Python hasta clases y herencia, y SQL hasta HAVING.
- Quiero aprender, no solo recibir código hecho.
- Respóndeme en español.

## Cómo trabajar

- Antes de escribir código, muéstrame un plan corto y espera mi confirmación.
- Avanza en pasos pequeños: una tarea por vez.
- Explica cada decisión técnica en pocas líneas: qué hiciste y por qué.
- Si hay más de una opción razonable, dime las opciones y cuál recomiendas.
- Sé directo: si algo es mala idea o va a complicar el proyecto, dímelo.
- Trabajamos por fases, empezando por el MVP. Solo implementa lo que esté en la fase actual de `PROYECTO.md`. Si se te ocurre algo útil que está en otra fase, anótalo en los pendientes sin hacerlo.
- No pases a la fase siguiente hasta que yo lo diga.
- No instales librerías nuevas sin avisarme y explicar para qué sirven.

## Stack

**v1** (carpeta `v1/`, la app oficial hasta que la v2 la reemplace):
- Python, SQLite y Streamlit.
- En el teléfono corre con stlite, publicada en GitHub Pages.
- Pruebas con pytest.

**v2** (Fase 4, carpeta `v2/`):
- TypeScript 6: el lenguaje, en modo estricto. Se pasa a la 7 cuando las herramientas de Svelte la soporten de forma estable.
- Node.js y npm: ejecutan las herramientas e instalan las librerías.
- Vite: servidor de desarrollo y armado de la app para publicar.
- Svelte 5: las pantallas (componentes `.svelte`). `svelte-check` revisa sus tipos.
- vite-plugin-pwa: genera el service worker y el manifiesto. Hace la app instalable, sin internet, y avisa cuando hay una versión nueva.
- Vitest: pruebas de la lógica (el equivalente de pytest).
- Playwright: pruebas en un navegador de verdad, simulando un teléfono. En el PC usa Edge.
- Biome: formato y revisión del código.
- Capacitor: empaqueta la app como APK de Android. Ya está configurado; la APK se arma cuando la v2 funcione (requiere el SDK de Android).
- SQLite oficial en el navegador (`@sqlite.org/sqlite-wasm`, guardado en OPFS con el VFS opfs-sahpool, dentro de un worker), con el mismo esquema que la v1 para que los datos pasen tal cual.
- GitHub Actions: corre las pruebas de la v1 y la v2 en cada push.
- Publicación en GitHub Pages.

Para dar algo por listo en la v2: `cd v2; npm run todo` (estilo, pruebas, tipos, armado y pruebas en navegador).

Cualquier herramienta nueva se agrega a esta lista cuando la apruebe.

## Código

- Nombres de variables y funciones en español en todo el proyecto. Cada lenguaje usa su convención: snake_case en Python (`sugerir_proxima_sesion`) y camelCase en TypeScript (`sugerirProximaSesion`).
- Todo el peso se guarda en kg; la conversión a lb ocurre solo al mostrar.
- La lógica de progresión va en funciones separadas de la interfaz, para poder probarla.
- Cada regla de progresión tiene pruebas con los casos de `PROYECTO.md`.
- Los datos de ejemplo van en un archivo aparte (`v1/datos_ejemplo.py`) y nunca se mezclan con mis datos reales.

## Pruebas

- Escribe las pruebas de la función de progresión antes o junto con la función.
- Antes de decir que algo está listo, ejecútalo y dime qué resultado obtuviste.

## Gastar menos tokens

- No leas archivos completos si basta con buscar la función que necesitas.
- No releas archivos que ya leíste en esta sesión, salvo que hayan cambiado.
- Respuestas breves: sin repetir el código que ya mostraste.
