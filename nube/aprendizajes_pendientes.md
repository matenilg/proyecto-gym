## 28-12-2026 · El service worker de la v1 ya no borra los cachés de la v2

**Qué se hizo:** en `v1/construir_web.py`, el service worker borra al activarse solo los cachés cuyo nombre empieza con `fornnido-v1`. Antes borraba todos los que no fueran el suyo. Se agregaron dos pruebas y se regeneró `docs/sw.js`.

**El concepto:** el navegador guarda los cachés por **origen** (protocolo + dominio + puerto), no por carpeta. `/proyecto-gym/` y `/proyecto-gym/v2/` son el mismo origen, así que cada app ve y puede borrar los cachés de la otra. El alcance (*scope*) del service worker sí va por carpeta, pero solo decide qué páginas atiende. Por eso cada app debe usar un prefijo propio en el nombre de sus cachés y limpiar solo ese prefijo. La base de datos no corría riesgo: la v1 la guarda en IndexedDB y la v2 en OPFS, no en estos cachés.

**Cómo hacerlo yo:**
1. Reproducir el error antes de corregirlo: servir las dos apps desde el mismo dominio, abrir la v2, actualizar la v1, cortar el servidor y volver a abrir la v2.
2. Ver los cachés en el navegador: F12 > Application > Cache Storage.
3. Filtrar antes de borrar: `nombre.startsWith(PREFIJO) && nombre !== CACHE`.
4. Comprobar que la prueba nueva falla con el código viejo. Si pasa con los dos, no prueba nada.
5. Ejecutar `construir_web.py`: `docs/sw.js` es un archivo generado y no se edita a mano.
