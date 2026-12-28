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
