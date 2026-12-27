import json
import re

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

from construir_web import (CARPETA, COLOR_FONDO, ICONOS, NOMBRE, SERVICE_WORKER, construir_manifiesto,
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
    assert manifiesto["start_url"] == "./"  # relativo: funciona en /proyecto-gym/ de GitHub Pages
    # Chrome exige íconos de 192 y 512 px para ofrecer «Instalar app».
    tamanos = {icono["sizes"] for icono in manifiesto["icons"]}
    assert {"192x192", "512x512"} <= tamanos
    assert any(icono["purpose"] == "maskable" for icono in manifiesto["icons"])


def test_los_iconos_existen():
    for archivo, tamano, _ in ICONOS:
        ruta = CARPETA / "docs" / "iconos" / archivo
        assert ruta.exists(), f"Falta {ruta}: ejecuta diseno/generar_iconos.py"
        cabecera = ruta.read_bytes()[:24]
        assert cabecera[:8] == b"\x89PNG\r\n\x1a\n"
        ancho, alto = int.from_bytes(cabecera[16:20], "big"), int.from_bytes(cabecera[20:24], "big")
        assert (ancho, alto) == (tamano, tamano)


def test_service_worker_guarda_para_usar_sin_internet():
    assert 'addEventListener("fetch"' in SERVICE_WORKER
    assert "caches.match" in SERVICE_WORKER and "cache.put" in SERVICE_WORKER