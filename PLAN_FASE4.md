# Plan Fase 4: Fornnido v2, una app que abra al instante

## Por qué demora hoy
- La app actual descarga y arranca Python dentro del navegador (stlite/Pyodide) cada vez que se abre: de 10 a 15 s.
- Ese tiempo es propio de la herramienta. Con ajustes se gana poco: para abrir en 1 o 2 s hay que dejar de correr Python en el teléfono.

## Opciones (elige una)
- **A. App web en TypeScript, instalable como ahora (recomendada).** Abre en alrededor de 1 s y funciona sin internet. Lee el mismo archivo SQLite de tu respaldo, así que tus datos pasan tal cual. Tiene la interfaz más flexible: temporizador, gráficos y vibración. Si después la quieres como APK de verdad, se empaqueta con Capacitor. En contra: hay que aprender TypeScript, que se parece a Python con tipos.
- **B. APK en Python con BeeWare (Toga + Briefcase).** Reutiliza casi toda la lógica y las pruebas en Python, y abre en 2 a 4 s. En contra: los controles disponibles son pocos (no trae gráficos ni botones segmentados), y necesita instalar el SDK de Android (varios GB).
- **C. APK nativa en Kotlin (Jetpack Compose + Room).** Es lo más "app" que existe. En contra: lenguaje y herramientas nuevas (Android Studio), y la curva de aprendizaje más larga.

## Pasos (si eliges A)
1. Medir el inicio actual en tu teléfono, para tener una línea base.
2. Armar el proyecto con Vite, TypeScript y Vitest. Son librerías nuevas: explico cada una antes de instalarla.
3. Traducir la lógica pura con sus pruebas, una por una y con los mismos casos de prueba: unidades, progresión, métricas, calentamiento, importar notas y la base de ejercicios.
4. Capa de datos: el mismo esquema SQLite (sql.js o wa-sqlite, guardado en el teléfono) y la importación del respaldo `.db` de la v1.
5. Pantallas, en el orden de uso:
   1. Registrar.
   2. Sugerencia y calentamiento.
   3. Temporizador.
   4. Progreso.
   5. Opciones.
   6. Peso corporal.
   7. Respaldo.
6. Uso sin internet (service worker) y publicación en GitHub Pages en `/v2`, al lado de la v1, sin reemplazarla.
7. Probar la v2 en el gym un par de semanas, pasar los datos y retirar la v1.

## Qué se mantiene
- Las reglas de progresión, las fuentes, la base de 400 ejercicios, la paleta y el ícono de Fornnido.
- El trabajo por fases y la regla de "pruebas antes de decir listo".

## Riesgos
- Mientras dure la Fase 4 hay dos versiones. La v1 sigue siendo la oficial hasta que la v2 la iguale.
- Traducir la lógica puede introducir errores. Por eso las pruebas se traducen primero.

## Preguntas para ti
- ¿A, B o C? ¿Te importa que sea APK, o basta con que se instale y abra rápido?
- ¿Prefieres aprender TypeScript o quedarte en Python aunque la app quede más limitada?
- ¿Algo de la v1 que quieras rediseñar en la v2, en vez de copiarlo igual?
