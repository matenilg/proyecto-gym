"""Genera los PNG del ícono (para el teléfono) a partir de diseno/icono.svg.

Usa Edge (viene con Windows) en modo "sin ventana" para sacar una captura del SVG:
así no hace falta instalar ninguna librería de imágenes.
Solo hay que ejecutarlo de nuevo si cambia el ícono.

Uso (desde v1/):  ..\\.venv\\Scripts\\python.exe diseno\\generar_iconos.py
"""

import subprocess
import tempfile
from pathlib import Path

CARPETA = Path(__file__).parent
SVG = CARPETA / "icono.svg"
DESTINO = CARPETA.parent.parent / "docs" / "iconos"  # diseno/ está en v1/; docs/ en la raíz
EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")

# nombre -> (tamaño en px, escala del dibujo).
# "maskable": Android recorta el ícono (círculo, gota...). El dibujo se achica al 80 %
# para que quede dentro de la "zona segura" y el fondo de brasa llene todo.
ICONOS = {
    "icono-192.png": (192, 1.0),
    "icono-512.png": (512, 1.0),
    "icono-maskable-512.png": (512, 0.8),
}


def svg_con_escala(svg: str, escala: float) -> str:
    if escala == 1.0:
        return svg
    margen = 50 * (1 - escala)  # centrado en un lienzo de 100 x 100
    return svg.replace('<g id="dibujo">', f'<g id="dibujo" transform="translate({margen} {margen}) scale({escala})">')


def capturar(svg: str, tamano: int, destino: Path) -> None:
    html = ('<!DOCTYPE html><html><body style="margin:0;overflow:hidden">'
            f'<div style="width:{tamano}px;height:{tamano}px">{svg}</div></body></html>')
    with tempfile.TemporaryDirectory() as carpeta:
        pagina = Path(carpeta) / "icono.html"
        pagina.write_text(html, encoding="utf-8")
        subprocess.run(
            [str(EDGE), "--headless=new", "--disable-gpu", "--hide-scrollbars",
             "--force-device-scale-factor=1", f"--window-size={tamano},{tamano}",
             f"--screenshot={destino}", pagina.as_uri()],
            check=True, capture_output=True, timeout=60,
        )


if __name__ == "__main__":
    DESTINO.mkdir(parents=True, exist_ok=True)
    svg = SVG.read_text(encoding="utf-8")
    for nombre, (tamano, escala) in ICONOS.items():
        capturar(svg_con_escala(svg, escala), tamano, DESTINO / nombre)
        print(f"Listo: docs/iconos/{nombre}")
