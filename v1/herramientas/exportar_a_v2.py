"""Exporta los datos de la v1 a JSON para la v2 (TypeScript no puede leer archivos de Python).

- ../v2/src/datos/configuracion.json: los modos, tus ejercicios (con su video) y los grupos por día.
- ../v2/src/datos/base_ejercicios.json: la base grande (400 ejercicios) y su versión.

configuracion.py y base_ejercicios_datos.py siguen siendo la fuente de verdad mientras exista la v1.
Hay que ejecutarlo cada vez que cambien; si se olvida, tests/test_exportar_a_v2.py falla.
Las claves pasan a camelCase (rep_min -> repMin), la convención de TypeScript.

Uso (desde v1/):  ..\\.venv\\Scripts\\python.exe herramientas\\exportar_a_v2.py
"""

import json
import sys
from pathlib import Path

V1 = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(V1))  # para importar los módulos de la v1 al ejecutarlo como script

from base_ejercicios_datos import BASE, VERSION  # noqa: E402
from configuracion import EJERCICIOS, GRUPOS_POR_DIA, MODOS, RENOMBRADOS, VIDEOS  # noqa: E402

DESTINO = V1.parent / "v2" / "src" / "datos"


def camel(clave: str) -> str:
    """rep_min -> repMin."""
    primera, *resto = clave.split("_")
    return primera + "".join(parte.capitalize() for parte in resto)


def con_claves_camel(datos: dict) -> dict:
    return {camel(clave): valor for clave, valor in datos.items()}


def configuracion() -> dict:
    ejercicios = []
    for ejercicio in EJERCICIOS:
        fila = con_claves_camel({"suma_peso_corporal": False, **ejercicio})
        fila["video"] = VIDEOS.get(ejercicio["nombre"])
        ejercicios.append(fila)
    return {
        "modos": [con_claves_camel(modo) for modo in MODOS],
        "ejercicios": ejercicios,
        "renombrados": RENOMBRADOS,
        "gruposPorDia": {dia: sorted(grupos) if grupos else None for dia, grupos in GRUPOS_POR_DIA.items()},
    }


def base_ejercicios() -> dict:
    return {"version": VERSION, "base": [con_claves_camel(e) for e in BASE]}


def como_texto(datos: dict) -> str:
    return json.dumps(datos, ensure_ascii=False, indent=2) + "\n"


ARCHIVOS = {"configuracion.json": configuracion, "base_ejercicios.json": base_ejercicios}

if __name__ == "__main__":
    DESTINO.mkdir(parents=True, exist_ok=True)
    for nombre, armar in ARCHIVOS.items():
        (DESTINO / nombre).write_text(como_texto(armar()), encoding="utf-8", newline="\n")
        print(f"Listo: v2/src/datos/{nombre}")
