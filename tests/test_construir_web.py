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
                "re", "unicodedata", "urllib", "pandas", "streamlit"}
    assert importados - estandar <= propios
