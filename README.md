# Proyecto Gym

Registro de entrenamiento con sugerencia explicable de la próxima sesión (doble progresión, modo hipertrofia).

Hecho con Python, SQLite y Streamlit. En el teléfono corre con [stlite](https://github.com/whitphx/stlite) desde GitHub Pages: https://matenilg.github.io/proyecto-gym/

## Mapa de carpetas

```
Proyecto-Gym/
├── app.py                 La pantalla (Streamlit). Solo interfaz: llama a db.py y unidades.py.
├── progresion.py          Regla de progresión: lógica pura, sin interfaz ni base de datos.
├── db.py                  Base de datos SQLite: tablas, guardar y leer.
├── unidades.py            Conversión kg <-> lb.
├── configuracion.py       Configuración REAL: modo y mis 38 ejercicios (por grupo).
├── datos_ejemplo.py       Datos INVENTADOS para probar; crea ejemplo.db.
├── respaldo.py            Descargar y restaurar una copia de la base.
├── metricas.py            1RM estimado (Epley), hora local y duración de la sesión.
├── graficos.py            Gráficos de línea con la paleta (Altair): eje ajustado, fechas dd/mm.
├── temporizador.py        Temporizador de descanso (JavaScript dentro de la página).
├── calentamiento.py       Series de calentamiento sugeridas (lógica pura).
├── base_ejercicios.py     Carga la base grande en la app (una vez por versión) y arma el link del video.
├── base_ejercicios_datos.py  Los 400 ejercicios traducidos. GENERADO: no editar a mano.
├── nuevo_ejercicio.py     Agregar ejercicios desde la app: validar y armar la propuesta.
├── importar_notas.py      Lee el texto pegado desde la app de notas y lo guarda.
├── construir_web.py       Arma docs/ (la app Fornnido para el teléfono): página, manifiesto y service worker.
├── tests/
│   ├── test_progresion.py   Pruebas de la regla de progresión (pytest).
│   ├── test_db.py           Pruebas de la base de datos (usa una base en memoria).
│   ├── test_configuracion.py Pruebas de la configuración y de kg <-> lb.
│   ├── test_datos_ejemplo.py Cada escenario de ejemplo da la sugerencia esperada.
│   ├── test_app.py          Prueba la pantalla sin navegador (AppTest de Streamlit).
│   ├── test_respaldo.py     Pruebas del respaldo.
│   ├── test_construir_web.py Pruebas de la página para el teléfono.
│   ├── test_importar_notas.py Pruebas del importador de notas.
│   ├── test_metricas.py     Pruebas del 1RM estimado y la hora de la sesión.
│   ├── test_graficos.py     Pruebas de los gráficos (eje, fechas, color).
│   ├── test_calentamiento.py Pruebas del calentamiento sugerido.
│   ├── test_base_ejercicios.py Pruebas de la base grande (búsqueda, video, que todo se pueda agregar).
│   └── test_nuevo_ejercicio.py Pruebas de agregar ejercicios.
├── diseno/
│   ├── icono.svg          Ícono de Fornnido (martillo y yunque). Fuente de los PNG.
│   ├── generar_iconos.py  Genera docs/iconos/*.png desde icono.svg (usa Edge, sin librerías).
│   └── propuestas_iconos.html  Propuestas de ícono y paleta (elegido: B). Se abre en el navegador.
├── v2/                    Fornnido v2 en TypeScript (Fase 4, en construcción). Proyecto aparte de la v1.
│   ├── package.json       Librerías y comandos (npm run ...). package-lock.json fija las versiones exactas.
│   ├── tsconfig.json      Configuración de TypeScript (modo estricto).
│   ├── vite.config.ts     Vite + Svelte + PWA (manifiesto, service worker) + Vitest.
│   ├── svelte.config.js   Permite TypeScript dentro de los componentes Svelte.
│   ├── playwright.config.ts  Pruebas en navegador (simula un Pixel 7; en el PC usa Edge).
│   ├── capacitor.config.ts   Nombre e identificador para la futura APK de Android.
│   ├── biome.json         Reglas de formato y revisión del código.
│   ├── index.html         Página de la v2.
│   ├── public/iconos/     Íconos de Fornnido (copia de docs/iconos).
│   ├── src/main.ts        Punto de entrada: monta App.svelte.
│   ├── src/App.svelte     Pantalla principal (en construcción).
│   ├── src/vite-env.d.ts  Tipos de lo que agregan Vite, Svelte y el PWA.
│   ├── src/logica/        Lógica pura traducida de la v1, cada archivo con su .test.ts al lado.
│   ├── e2e/               Pruebas en navegador (Playwright).
│   ├── node_modules/      Librerías instaladas por npm. No se sube a GitHub.
│   └── dist/              La app armada (npm run build). No se sube a GitHub.
├── .github/workflows/pruebas.yml  GitHub Actions: corre las pruebas de v1 y v2 en cada push.
├── herramientas/
│   └── generar_base_ejercicios.py  Genera base_ejercicios_datos.py (traducciones; necesita internet).
├── docs/                  Lo que publica GitHub Pages. TODO GENERADO: no editar a mano.
│   ├── index.html         La app (construir_web.py).
│   ├── manifest.webmanifest  Nombre, ícono y colores para «Instalar app» (construir_web.py).
│   ├── sw.js              Service worker: la app abre sin internet (construir_web.py).
│   └── iconos/            PNG del ícono (diseno/generar_iconos.py).
│
├── PROYECTO.md            Objetivo, fases, reglas, decisiones y pendientes.
├── FUENTES.md             Fuentes de los modos y del calentamiento (las de Fase 3, por revisar).
├── PLAN_FASE4.md          Plan de la Fase 4: Fornnido v2 en TypeScript.
├── PLAN_FASE3.md          Plan y diseño de la Fase 3 (implementada el 27-12-2026).
├── CLAUDE.md              Instrucciones para trabajar con Claude Code.
├── README.md              Este archivo.
├── .streamlit/config.toml Colores de la app (tema de la forja). Lo usan el PC y el teléfono.
├── requirements.txt       Librerías del proyecto con versión fija.
├── pytest.ini             Configuración de las pruebas.
├── .gitignore             Lo que Git no sube.
├── .gitattributes         Fin de línea LF en todos los archivos (evita las advertencias LF/CRLF).
│
│   Solo en el PC (no se suben a GitHub):
├── Aprendizajes.md        Bitácora personal de lo aprendido.
├── gym.db                 TUS DATOS REALES (se crea al usar la app con la base "Real").
├── ejemplo.db             Base con datos inventados (se regenera con datos_ejemplo.py).
├── *.antes_de_restaurar   Copia automática de la base antes de restaurar un respaldo.
├── .venv/                 Entorno virtual con Python y las librerías.
├── .git/                  Historial de Git.
├── __pycache__/           Generada por Python. No se abre ni se edita.
└── .pytest_cache/         Generada por pytest. No se abre ni se edita.
```

Próximamente (Fase 1): versión para el teléfono.

## Comandos

```
.venv\Scripts\streamlit.exe run app.py       # abrir la app en el PC (http://localhost:8501)
.venv\Scripts\python.exe -m pytest -v        # correr las pruebas
.venv\Scripts\python.exe datos_ejemplo.py    # regenerar ejemplo.db y ver sus sugerencias
.venv\Scripts\python.exe construir_web.py    # rearmar la app del teléfono (luego commit + push de docs/)
.venv\Scripts\python.exe diseno\generar_iconos.py  # solo si cambia el ícono
.venv\Scripts\python.exe herramientas\generar_base_ejercicios.py  # solo si cambian las traducciones
cd v2; npm test                              # (v2) correr las pruebas de TypeScript
cd v2; npm run dev                           # (v2) abrir la v2 en el PC mientras se desarrolla
cd v2; npm run build                         # (v2) verificar tipos y armar la app en v2/dist
cd v2; npm run e2e                           # (v2) pruebas en navegador (Playwright)
cd v2; npm run formato                       # (v2) ordenar el formato del código (Biome)
cd v2; npm run todo                          # (v2) todo junto: estilo, pruebas, tipos, armado y navegador
```
