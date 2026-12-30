import json
import re
import shutil
import subprocess

import pytest

from construir_web import ARCHIVOS, construir_html, leer_archivos


def archivos_dentro_del_html(html: str) -> dict:
    """Saca el objeto `files: {...}` del HTML y lo vuelve a leer como JSON."""
    bloque = re.search(r"files: (\{.*?\n\}),\n", html, re.DOTALL).group(1)
    return json.loads(bloque)


def test_el_codigo_entra_intacto():
    # Código con todo lo que podría romper el JavaScript: comillas, backticks, ${}, barras, tildes.
    raro = 'x = "a\\\\b"\ny = `${z}`\n# ñandú </script>?\n'
    html = construir_html({"app.py": raro})
    assert archivos_dentro_del_html(html) == {"app.py": raro}
    # El navegador corta el <script> en el primer "</script>": solo debe estar el de la plantilla.
    assert html.count("</script>") == 1


def test_incluye_todos_los_modulos_de_la_app():
    html = construir_html(leer_archivos())
    assert set(archivos_dentro_del_html(html)) == set(ARCHIVOS)
    assert 'idbfsMountpoints: ["/mnt"]' in html
    assert 'entrypoint: "app.py"' in html


def test_los_modulos_importados_por_la_app_estan_incluidos():
    # Si app.py importa un módulo nuevo y se olvida agregarlo a ARCHIVOS, en el teléfono fallaría.
    codigo = "\n".join(leer_archivos().values())
    importados = set(re.findall(r"^(?:from|import) (\w+)", codigo, re.MULTILINE))
    propios = {nombre.removesuffix(".py") for nombre in ARCHIVOS}
    estandar = {"datetime", "os", "sys", "json", "sqlite3", "shutil", "tempfile", "dataclasses",
                "re", "unicodedata", "urllib", "math", "pandas", "altair", "streamlit"}
    assert importados - estandar <= propios


# ---------- App instalable (Fornnido) ----------

from pathlib import Path

from construir_web import (DOCS, COLOR_FONDO, ICONOS, NOMBRE, SERVICE_WORKER, construir_manifiesto,
                           leer_tema)


def test_el_tema_sale_de_config_toml():
    tema = leer_tema()
    assert tema["theme.base"] == "dark"
    assert tema["theme.backgroundColor"].upper() == COLOR_FONDO  # el mismo carbón en todos lados
    assert set(tema) <= {"theme.base", "theme.primaryColor", "theme.backgroundColor",
                         "theme.secondaryBackgroundColor", "theme.textColor",
                         "theme.blueColor", "theme.blueBackgroundColor", "theme.blueTextColor"}


def test_la_pagina_enlaza_manifiesto_tema_y_service_worker():
    html = construir_html({"app.py": "print(1)"}, {"theme.primaryColor": "#E8590C"})
    assert f"<title>{NOMBRE}</title>" in html
    assert '<link rel="manifest" href="manifest.webmanifest" />' in html
    assert 'navigator.serviceWorker.register("sw.js")' in html
    assert 'streamlitConfig: {"theme.primaryColor": "#E8590C"}' in html
    assert html.count("</script>") == 1


def test_manifiesto_instalable():
    manifiesto = construir_manifiesto()
    json.dumps(manifiesto)  # debe poder escribirse como JSON
    assert manifiesto["name"] == "Fornnido" and manifiesto["display"] == "standalone"
    # Chrome exige íconos de 192 y 512 px para ofrecer «Instalar app».
    tamanos = {icono["sizes"] for icono in manifiesto["icons"]}
    assert {"192x192", "512x512"} <= tamanos
    assert any(icono["purpose"] == "maskable" for icono in manifiesto["icons"])


def test_los_iconos_existen():
    for archivo, tamano, _ in ICONOS:
        ruta = DOCS / "iconos" / archivo
        assert ruta.exists(), f"Falta {ruta}: ejecuta diseno/generar_iconos.py"
        cabecera = ruta.read_bytes()[:24]
        assert cabecera[:8] == b"\x89PNG\r\n\x1a\n"
        ancho, alto = int.from_bytes(cabecera[16:20], "big"), int.from_bytes(cabecera[20:24], "big")
        assert (ancho, alto) == (tamano, tamano)


def test_manifiesto_solo_es_dueno_de_su_pagina():
    # Si el alcance fuera toda la carpeta ("./"), Android abriría /v2/ dentro de la app de la v1.
    manifiesto = construir_manifiesto()
    assert manifiesto["scope"] == "./index.html"
    assert manifiesto["start_url"] == "./index.html"  # debe quedar dentro del alcance
    # La «cédula» de la app instalada: la misma que tenía antes sin id (su start_url de entonces).
    # Si cambiara, el teléfono la tomaría por otra app.
    assert manifiesto["id"] == "/proyecto-gym/"


def test_service_worker_guarda_para_usar_sin_internet():
    assert 'addEventListener("fetch"' in SERVICE_WORKER
    assert "caches.match" in SERVICE_WORKER and "cache.put" in SERVICE_WORKER


# Un navegador de mentira: lo justo para ejecutar el «activate» del service worker en Node.
SIMULADOR = """
const nombres = new Set(JSON.parse(process.argv[1]));
const eventos = {};
globalThis.caches = { keys: async () => [...nombres], delete: async (n) => nombres.delete(n) };
globalThis.self = { addEventListener: (tipo, f) => { eventos[tipo] = f; }, clients: { claim: async () => {} } };
%s
let tarea;
eventos.activate({ waitUntil: (promesa) => { tarea = promesa; } });
tarea.then(() => console.log(JSON.stringify([...nombres])));
"""


@pytest.mark.skipif(shutil.which("node") is None, reason="necesita Node.js (el mismo de la v2)")
def test_service_worker_borra_solo_los_caches_de_la_v1():
    de_la_v2 = "workbox-precache-v2-https://matenilg.github.io/proyecto-gym/v2/"
    antes = ["fornnido-v1", "fornnido-v1-anterior", de_la_v2, "otra-app"]
    resultado = subprocess.run(["node", "-e", SIMULADOR % SERVICE_WORKER, json.dumps(antes)],
                               capture_output=True, text=True, encoding="utf-8", check=True)
    assert json.loads(resultado.stdout) == ["fornnido-v1", de_la_v2, "otra-app"]


# Otro navegador de mentira: manda un pedido al «fetch» y cuenta si la v1 lo respondió.
SIMULADOR_FETCH = """
const eventos = {};
globalThis.self = { addEventListener: (tipo, f) => { eventos[tipo] = f; },
                    location: new URL("https://matenilg.github.io/proyecto-gym/sw.js") };
globalThis.fetch = async () => new Response("ok");
globalThis.caches = { match: async () => undefined, open: async () => ({ put: async () => {} }) };
%s
const respondidos = [];
for (const url of JSON.parse(process.argv[1])) {
  eventos.fetch({ request: new Request(url), respondWith: () => respondidos.push(url) });
}
console.log(JSON.stringify(respondidos));
"""


@pytest.mark.skipif(shutil.which("node") is None, reason="necesita Node.js (el mismo de la v2)")
def test_service_worker_no_atiende_la_carpeta_de_la_v2():
    base = "https://matenilg.github.io/proyecto-gym/"
    pedidos = [base, base + "index.html", base + "v2/", base + "v2/assets/app.js", base + "v2-no-es/x.js"]
    resultado = subprocess.run(["node", "-e", SIMULADOR_FETCH % SERVICE_WORKER, json.dumps(pedidos)],
                               capture_output=True, text=True, encoding="utf-8", check=True)
    assert json.loads(resultado.stdout) == [base, base + "index.html", base + "v2-no-es/x.js"]


def test_docs_tiene_el_service_worker_actual():
    publicado = (DOCS / "sw.js").read_text(encoding="utf-8")
    assert publicado == SERVICE_WORKER, "Ejecuta construir_web.py y haz commit de docs/"
