# Proyecto Gym

Registro de entrenamiento con sugerencia explicable de la próxima sesión (doble progresión, modo hipertrofia).

**v1** (carpeta `v1/`, la oficial hoy): Python, SQLite y Streamlit. En el teléfono corre con [stlite](https://github.com/whitphx/stlite) desde GitHub Pages: https://matenilg.github.io/proyecto-gym/

**v2** (carpeta `v2/`, Fase 4 en construcción): TypeScript, Svelte y SQLite en el navegador, para que abra al instante.

## Mapa de carpetas

```
Proyecto-Gym/
├── PROYECTO.md            Objetivo, fases, reglas, decisiones y pendientes. EMPIEZA AQUÍ.
├── README.md              Este archivo: mapa y comandos.
├── CLAUDE.md              Instrucciones para trabajar con Claude Code (debe estar en la raíz).
├── Aprendizajes.md        Bitácora personal de lo aprendido. Solo en el PC (no se sube).
│
├── v1/                    FORNNIDO v1 (Python + Streamlit): la app oficial hoy. Se retira en el paso 7 de la Fase 4.
│   ├── app.py             La pantalla (Streamlit). Solo interfaz: llama a los demás módulos.
│   ├── progresion.py      Regla de progresión: lógica pura, sin interfaz ni base de datos.
│   ├── db.py              Base de datos SQLite: tablas, guardar y leer.
│   ├── unidades.py        Conversión kg <-> lb.
│   ├── configuracion.py   Configuración REAL: modos y mis 38 ejercicios.
│   ├── datos_ejemplo.py   Datos INVENTADOS para probar; crea ejemplo.db.
│   ├── respaldo.py        Descargar y restaurar una copia de la base.
│   ├── metricas.py        1RM estimado (Epley), hora local y duración de la sesión.
│   ├── graficos.py        Gráficos de línea con la paleta (Altair).
│   ├── temporizador.py    Temporizador de descanso (JavaScript dentro de la página).
│   ├── selector.py     Selector de ejercicio propio: busca ignorando tildes (componente con JavaScript).
│   ├── calentamiento.py   Series de calentamiento sugeridas (lógica pura).
│   ├── base_ejercicios.py Carga la base grande en la app y arma el link del video.
│   ├── base_ejercicios_datos.py  Los 64 ejercicios de la base limpia, traducidos. GENERADO: no editar a mano.
│   ├── nuevo_ejercicio.py Agregar ejercicios desde la app: validar y armar la propuesta.
│   ├── importar_notas.py  Lee el texto pegado desde la app de notas y lo guarda.
│   ├── construir_web.py   Arma ../docs/ (la app del teléfono): página, manifiesto y service worker.
│   ├── tests/             Pruebas (pytest): un test_<módulo>.py por cada módulo.
│   ├── herramientas/      generar_base_ejercicios.py (crea base_ejercicios_datos.py; necesita internet) y
│   │                      exportar_a_v2.py (pasa configuración y base a JSON para la v2).
│   │                      generar_respaldo_de_prueba.py (crea v2/e2e/datos/respaldo_v1.db).
│   ├── diseno/            icono.svg (el ícono) y generar_iconos.py (crea ../docs/iconos/*.png con Edge).
│   ├── .streamlit/config.toml  Colores de la app (tema de la forja). Lo usan el PC y el teléfono.
│   ├── requirements.txt   Librerías de Python con versión fija.
│   ├── pytest.ini         Configuración de las pruebas.
│   │   Solo en el PC (no se suben):
│   ├── gym.db             TUS DATOS REALES (base "Real" en el PC).
│   ├── ejemplo.db         Datos inventados (se regenera con datos_ejemplo.py).
│   └── *.antes_de_restaurar  Copia automática de la base antes de restaurar un respaldo.
│
├── v2/                    FORNNIDO v2 (TypeScript + Svelte): Fase 4, en construcción.
│   ├── src/logica/        Lógica pura traducida de la v1, cada archivo con su .test.ts al lado.
│   ├── src/datos/         configuracion.json y base_ejercicios.json. GENERADOS desde la v1: no editar a mano.
│   ├── src/bd/            Base de datos (SQLite en el navegador):
│   │   ├── bd.ts          Tablas, guardar y leer (traducción de db.py). Mismo esquema que la v1.
│   │   ├── carga.ts       Cargar configuración y base grande; guardar lo importado de las notas.
│   │   ├── respaldo.ts    Validar un respaldo .db antes de restaurarlo y resumir qué trae (series, última fecha).
│   │   ├── desdeV1.ts     Leer la base de la v1 desde IndexedDB (donde la guarda stlite), para traerla sin archivo.
│   │   ├── trabajador.ts  El worker: abre la base en el almacenamiento del navegador (OPFS) y atiende pedidos.
│   │   ├── cliente.ts     Lo que usan las pantallas: await base.listarEjercicios(), etc.
│   │   ├── consultas.ts   Lo que necesita cada pantalla en un solo viaje al worker (datosParaRegistrar, datosParaProgreso).
│   │   └── enMemoria.ts   Base en memoria para las pruebas (nunca toca datos reales).
│   ├── src/App.svelte     Estructura: cabecera con la fecha, pestañas abajo (Registrar, Progreso, Más).
│   ├── src/estilos.css    Paleta y estilos comunes (carbón, bronce, lava, brasa).
│   ├── src/pantallas/     Una pestaña por archivo: Registrar.svelte, Progreso.svelte, Mas.svelte.
│   │   └── mas/           Secciones de Más: PesoCorporal, ImportarNotas, OpcionesEjercicio, AgregarEjercicio.
│   ├── src/componentes/   Piezas reutilizables: Contador (− número +), SelectorEjercicio (lista con buscador), Temporizador, Grafico (línea en SVG).
│   ├── src/estado/        Datos compartidos entre pantallas (descanso en curso, calentamiento hecho).
│   ├── src/main.ts        Punto de entrada: monta App.svelte.
│   ├── src/vite-env.d.ts  Tipos de lo que agregan Vite, Svelte y el PWA.
│   ├── e2e/               Pruebas en navegador (Playwright), servidas en /v2/ como en GitHub Pages; ayuda.ts: pasos comunes.
│   │                      sin_internet.spec.ts: abre sin red. desde_v1.spec.ts: traer los datos de la v1.
│   │                      datos/respaldo_v1.db: respaldo de prueba.
│   ├── public/iconos/     Íconos de Fornnido (copia de docs/iconos).
│   ├── index.html         Página de la v2.
│   ├── package.json       Librerías y comandos (npm run ...). package-lock.json fija las versiones exactas.
│   ├── tsconfig.json      Configuración de TypeScript (modo estricto).
│   ├── vite.config.ts     Vite + Svelte + PWA (manifiesto, service worker) + Vitest.
│   ├── svelte.config.js   Permite TypeScript dentro de los componentes Svelte.
│   ├── playwright.config.ts  Pruebas en navegador (simula un Pixel 7; en el PC usa Edge).
│   ├── capacitor.config.ts   Nombre e identificador para la futura APK de Android.
│   ├── biome.json         Reglas de formato y revisión del código.
│   │   Solo en el PC (se regeneran, no se suben):
│   ├── node_modules/      Librerías instaladas por npm.
│   └── dist/              La app armada para las pruebas (npm run build). La publicada va a ../docs/v2 (npm run publicar).
│
├── docs/                  Lo que publica GitHub Pages (el nombre lo exige GitHub). TODO GENERADO: no editar a mano.
│   ├── index.html         La app v1 del teléfono (v1/construir_web.py).
│   ├── manifest.webmanifest  Nombre, ícono y colores para «Instalar app».
│   ├── sw.js              Service worker: la app abre sin internet. No atiende la carpeta v2/.
│   ├── iconos/            PNG del ícono (v1/diseno/generar_iconos.py).
│   └── v2/                La app v2 armada (cd v2; npm run publicar): https://matenilg.github.io/proyecto-gym/v2/
│
├── documentacion/
│   ├── FUENTES.md         Fuentes de los modos y del calentamiento (las 5 a 8, por revisar).
│   ├── PLAN_FASE4.md      Plan de la Fase 4: Fornnido v2 en TypeScript (la fase actual).
│   └── planes/PLAN_FASE3.md  Plan de la Fase 3 (terminada). Se guarda como historial.
│
├── nube/                  Trabajo en la nube de Claude (claude.ai/code): solo para hacer pendientes ya definidos.
│   ├── LEEME.md           Cómo se usa la nube y el buzón.
│   ├── preparar.sh        Instala las librerías de Python y npm al iniciar cada sesión en la nube (usa el Chromium que ya trae).
│   └── aprendizajes_pendientes.md  Buzón (aparece solo tras una sesión en la nube; se vacía en el PC). Solo contenido técnico.
│
├── .github/workflows/pruebas.yml  GitHub Actions: corre las pruebas de v1 y v2 en cada push.
├── .gitignore             Lo que Git no sube.
├── .gitattributes         Fin de línea LF en todos los archivos (evita las advertencias LF/CRLF).
│   Solo en el PC:
├── .venv/                 Entorno virtual de Python (para la v1). Se queda en la raíz.
└── .git/                  Historial de Git.
```

## Comandos

v1, desde la carpeta `v1/` (primero `cd v1`):

```
..\.venv\Scripts\streamlit.exe run app.py       # abrir la app en el PC (http://localhost:8501)
..\.venv\Scripts\python.exe -m pytest -v        # correr las pruebas
..\.venv\Scripts\python.exe datos_ejemplo.py    # regenerar ejemplo.db y ver sus sugerencias
..\.venv\Scripts\python.exe construir_web.py    # rearmar la app del teléfono (luego commit + push de docs/)
..\.venv\Scripts\python.exe diseno\generar_iconos.py  # solo si cambia el ícono
..\.venv\Scripts\python.exe herramientas\generar_base_ejercicios.py  # solo si cambian las traducciones
..\.venv\Scripts\python.exe herramientas\exportar_a_v2.py  # tras cambiar configuracion.py o la base (la v2 lee JSON)
```

v2, desde la carpeta `v2/` (primero `cd v2`):

```
npm test          # correr las pruebas de la lógica (Vitest)
npm run dev       # abrir la v2 en el PC mientras se desarrolla
npm run build     # verificar tipos y armar la app en v2/dist
npm run e2e       # pruebas en navegador (Playwright)
npm run formato   # ordenar el formato del código (Biome)
npm run todo      # todo junto: estilo, pruebas, tipos, armado y navegador
```
