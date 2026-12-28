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
