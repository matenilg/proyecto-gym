"""Arma docs/index.html: la app completa para el teléfono (stlite + GitHub Pages).

Copia el código de los archivos .py dentro de la página. Hay que volver a ejecutarlo
cada vez que cambie el código, y después hacer commit + push de docs/index.html.

Uso:  .venv\\Scripts\\python.exe construir_web.py
"""

import json
from pathlib import Path

CARPETA = Path(__file__).parent
DESTINO = CARPETA / "docs" / "index.html"
VERSION_STLITE = "1.16.0"  # trae Streamlit 1.69.0, igual que requirements.txt

# Los módulos que usa la app (no las pruebas ni este archivo).
ARCHIVOS = [
    "app.py",
    "db.py",
    "progresion.py",
    "unidades.py",
    "configuracion.py",
    "datos_ejemplo.py",
    "respaldo.py",
    "importar_notas.py",
    "metricas.py",
    "nuevo_ejercicio.py",
]

PLANTILLA = """<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Gym</title>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@stlite/browser@{version}/build/stlite.css" />
</head>
<body>
  <!-- Archivo GENERADO por construir_web.py: no editar a mano. -->
  <div id="root"></div>
  <script type="module">
    import {{ mount }} from "https://cdn.jsdelivr.net/npm/@stlite/browser@{version}/build/stlite.js";

    mount(
      {{
        // /mnt se guarda en el almacenamiento del navegador (IndexedDB): sobrevive a cerrarlo.
        idbfsMountpoints: ["/mnt"],
        entrypoint: "app.py",
        files: {archivos},
      }},
      document.getElementById("root"),
    );
  </script>
</body>
</html>
"""


def leer_archivos(carpeta: Path = CARPETA) -> dict[str, str]:
    return {nombre: (carpeta / nombre).read_text(encoding="utf-8") for nombre in ARCHIVOS}


def construir_html(archivos: dict[str, str]) -> str:
    # json.dumps convierte cada código en un texto válido de JavaScript
    # (escapa comillas, saltos de línea y barras invertidas).
    # "</" se escribe "<\/" (mismo texto para JSON/JS): si no, un "</script>" dentro
    # del código cerraría la etiqueta <script> de la página antes de tiempo.
    archivos_js = json.dumps(archivos, indent=2, ensure_ascii=False).replace("</", "<\\/")
    return PLANTILLA.format(version=VERSION_STLITE, archivos=archivos_js)


if __name__ == "__main__":
    DESTINO.write_text(construir_html(leer_archivos()), encoding="utf-8")
    print(f"Listo: {DESTINO} ({len(ARCHIVOS)} archivos de Python incluidos)")
