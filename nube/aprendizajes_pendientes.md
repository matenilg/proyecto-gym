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
