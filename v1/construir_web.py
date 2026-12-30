"""Arma la app del teléfono en docs/ (stlite + GitHub Pages): Fornnido.

- docs/index.html: la app completa (copia el código de los .py dentro de la página).
- docs/manifest.webmanifest: nombre, ícono y colores; con esto Chrome ofrece «Instalar app».
- docs/sw.js: service worker; guarda en el teléfono lo que la app descarga para abrirla sin internet.

Hay que volver a ejecutarlo cada vez que cambie el código, y después hacer commit + push de docs/.
Los íconos (docs/iconos/) se generan aparte con diseno/generar_iconos.py.

Uso (desde v1/):  ..\\.venv\\Scripts\\python.exe construir_web.py
"""

import json
import tomllib
from pathlib import Path

CARPETA = Path(__file__).parent
DOCS = CARPETA.parent / "docs"  # en la raíz del proyecto: GitHub Pages la exige ahí
DESTINO = DOCS / "index.html"
VERSION_STLITE = "1.16.0"  # trae Streamlit 1.69.0, igual que requirements.txt

NOMBRE = "Fornnido"
COLOR_FONDO = "#1C1410"  # carbón (mismo que backgroundColor de .streamlit/config.toml)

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
    "graficos.py",
    "calentamiento.py",
    "temporizador.py",
    "selector.py",
    "base_ejercicios.py",
    "base_ejercicios_datos.py",
]

ICONOS = [  # (archivo en docs/iconos, tamaño, propósito)
    ("icono-192.png", 192, "any"),
    ("icono-512.png", 512, "any"),
    ("icono-maskable-512.png", 512, "maskable"),
]

PLANTILLA = """<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{nombre}</title>
  <meta name="theme-color" content="{color}" />
  <link rel="manifest" href="manifest.webmanifest" />
  <link rel="icon" type="image/png" href="iconos/icono-192.png" />
  <link rel="apple-touch-icon" href="iconos/icono-192.png" />
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@stlite/browser@{version}/build/stlite.css" />
  <style>body {{ background: {color}; }}</style>
</head>
<body>
  <!-- Archivo GENERADO por construir_web.py: no editar a mano. -->
  <div id="root"></div>
  <script type="module">
    // Service worker: permite abrir la app sin internet (ver sw.js).
    if ("serviceWorker" in navigator) {{
      navigator.serviceWorker.register("sw.js");
    }}

    import {{ mount }} from "https://cdn.jsdelivr.net/npm/@stlite/browser@{version}/build/stlite.js";

    mount(
      {{
        // /mnt se guarda en el almacenamiento del navegador (IndexedDB): sobrevive a cerrarlo.
        idbfsMountpoints: ["/mnt"],
        entrypoint: "app.py",
        streamlitConfig: {tema},
        files: {archivos},
      }},
      document.getElementById("root"),
    );
  </script>
</body>
</html>
"""

# Estrategia del service worker:
# - Archivos propios (index.html, manifiesto, íconos): primero internet, para recibir siempre la
#   última versión; si no hay señal (o tarda más de 4 s), la copia guardada.
# - Todo lo demás (stlite, Python, librerías desde el CDN): primero la copia guardada. Sus links
#   incluyen la versión, así que nunca cambian: se descargan una vez y quedan en el teléfono.
# - La carpeta v2/ no la atiende: es de la v2, que tiene su propio service worker.
# - Al activarse borra solo los cachés de la v1. El navegador comparte los cachés entre todas las
#   páginas del mismo dominio, y ahí también estará la v2: borrar los suyos la dejaría sin uso sin internet.
SERVICE_WORKER = """// Archivo GENERADO por construir_web.py: no editar a mano.
const PREFIJO = "fornnido-v1";  // todos los cachés de la v1 empiezan así
const CACHE = PREFIJO;
const ESPERA_MAXIMA_MS = 4000;

self.addEventListener("install", () => self.skipWaiting());

self.addEventListener("activate", (evento) => {
  evento.waitUntil((async () => {
    for (const nombre of await caches.keys()) {
      // Solo cachés anteriores de la v1; los de la v2 (mismo dominio) no se tocan.
      if (nombre.startsWith(PREFIJO) && nombre !== CACHE) await caches.delete(nombre);
    }
    await self.clients.claim();
  })());
});

async function guardar(pedido, respuesta) {
  if (respuesta.ok || respuesta.type === "opaque") {
    const cache = await caches.open(CACHE);
    await cache.put(pedido, respuesta);
  }
}

function conLimite(promesa, ms) {
  return new Promise((resolver, rechazar) => {
    const reloj = setTimeout(() => rechazar(new Error("sin respuesta")), ms);
    promesa.then((v) => { clearTimeout(reloj); resolver(v); },
                 (e) => { clearTimeout(reloj); rechazar(e); });
  });
}

async function primeroInternet(pedido) {
  const descarga = fetch(pedido).then((respuesta) => {
    guardar(pedido, respuesta.clone());
    return respuesta;
  });
  try {
    return await conLimite(descarga, ESPERA_MAXIMA_MS);
  } catch {
    const guardada = await caches.match(pedido, { ignoreSearch: true }) || await paginaGemela(pedido);
    return guardada || descarga;  // sin copia: se sigue esperando a internet
  }
}

// "./" e "./index.html" son la misma página. La app instalada ahora abre "index.html", pero la copia
// guardada puede estar con el otro nombre: sin internet, se usa la que haya.
async function paginaGemela(pedido) {
  if (pedido.mode !== "navigate") return undefined;
  const carpeta = new URL("./", self.location).href;
  const url = pedido.url.split(/[?#]/)[0];
  if (url === carpeta) return caches.match(carpeta + "index.html");
  if (url === carpeta + "index.html") return caches.match(carpeta);
  return undefined;
}

async function primeroGuardado(pedido) {
  const guardada = await caches.match(pedido);
  if (guardada) return guardada;
  const respuesta = await fetch(pedido);
  guardar(pedido, respuesta.clone());
  return respuesta;
}

self.addEventListener("fetch", (evento) => {
  const pedido = evento.request;
  const url = new URL(pedido.url);
  if (pedido.method !== "GET" || !url.protocol.startsWith("http")) return;
  // La carpeta v2/ es de la v2, que tiene su propio service worker: la v1 no la toca.
  if (url.origin === self.location.origin && url.pathname.startsWith(new URL("v2/", self.location).pathname)) return;
  evento.respondWith(url.origin === self.location.origin ? primeroInternet(pedido) : primeroGuardado(pedido));
});
"""


def leer_archivos(carpeta: Path = CARPETA) -> dict[str, str]:
    return {nombre: (carpeta / nombre).read_text(encoding="utf-8") for nombre in ARCHIVOS}


def leer_tema(carpeta: Path = CARPETA) -> dict[str, str]:
    """La sección [theme] de .streamlit/config.toml, como la pide stlite: {"theme.base": "dark", ...}."""
    with open(carpeta / ".streamlit" / "config.toml", "rb") as archivo:
        tema = tomllib.load(archivo).get("theme", {})
    return {f"theme.{clave}": valor for clave, valor in tema.items()}


def construir_html(archivos: dict[str, str], tema: dict[str, str] | None = None) -> str:
    # json.dumps convierte cada código en un texto válido de JavaScript
    # (escapa comillas, saltos de línea y barras invertidas).
    # "</" se escribe "<\\/" (mismo texto para JSON/JS): si no, un "</script>" dentro
    # del código cerraría la etiqueta <script> de la página antes de tiempo.
    archivos_js = json.dumps(archivos, indent=2, ensure_ascii=False).replace("</", "<\\/")
    tema_js = json.dumps(tema or {}, ensure_ascii=False)
    return PLANTILLA.format(version=VERSION_STLITE, archivos=archivos_js, tema=tema_js,
                            nombre=NOMBRE, color=COLOR_FONDO)


def construir_manifiesto() -> dict:
    return {
        "name": NOMBRE,
        "short_name": NOMBRE,
        "description": "Registro de entrenamiento con sugerencias de progresión.",
        "lang": "es",
        # Dueña solo de su página: con "./" (toda la carpeta), Android abría /v2/ dentro de esta app.
        "id": "/proyecto-gym/",          # su identidad de siempre (antes, sin id, era su start_url "./")
        "start_url": "./index.html",
        "scope": "./index.html",
        "display": "standalone",       # pantalla completa, sin la barra del navegador
        "orientation": "portrait",
        "background_color": COLOR_FONDO,  # pantalla de carga al abrir
        "theme_color": COLOR_FONDO,       # barra de estado del teléfono
        "icons": [{"src": f"iconos/{archivo}", "sizes": f"{tamano}x{tamano}",
                   "type": "image/png", "purpose": proposito}
                  for archivo, tamano, proposito in ICONOS],
    }


if __name__ == "__main__":
    DESTINO.write_text(construir_html(leer_archivos(), leer_tema()), encoding="utf-8", newline="\n")
    (DOCS / "manifest.webmanifest").write_text(
        json.dumps(construir_manifiesto(), indent=2, ensure_ascii=False), encoding="utf-8", newline="\n")
    (DOCS / "sw.js").write_text(SERVICE_WORKER, encoding="utf-8", newline="\n")
    print(f"Listo: docs/ ({len(ARCHIVOS)} archivos de Python, manifiesto y service worker)")
