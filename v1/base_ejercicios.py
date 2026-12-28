"""La base grande de ejercicios (Fase 3): se carga entera en la app, junto a los de configuracion.py.

Los datos están en base_ejercicios_datos.py (generado por herramientas/generar_base_ejercicios.py).
Cada ejercicio de la base queda con las mismas categorías que los tuyos: grupo (push/pull/legs/core),
tipo, equipo (salto y unidad), mancuernas, rango y video.
"""

from urllib.parse import quote_plus

import db
from base_ejercicios_datos import BASE, VERSION
from nuevo_ejercicio import armar_ejercicio, clave

# Rango de los ejercicios de la base: el mismo criterio de tus ejercicios (compuestos 6–10, aislados 10–12).
RANGO_SUGERIDO = {"compuesto": (6, 10), "aislado": (10, 12)}


def video_de(nombre: str) -> str:
    """Link de búsqueda en YouTube: siempre funciona, sin depender de un video puntual que pueda borrarse."""
    return "https://www.youtube.com/results?search_query=" + quote_plus(f"{nombre} técnica")


def disponibles(nombres_existentes: list[str], base: list[dict] = BASE) -> list[dict]:
    """La base sin los ejercicios que ya tienes (mismo nombre, sin importar tildes ni mayúsculas)."""
    tuyos = {clave(nombre) for nombre in nombres_existentes}
    return [e for e in base if clave(e["nombre"]) not in tuyos]


def como_ejercicio(ejercicio_base: dict) -> dict:
    """Un ejercicio de la base, con el mismo formato que EJERCICIOS en configuracion.py."""
    rep_min, rep_max = RANGO_SUGERIDO[ejercicio_base["tipo"]]
    return armar_ejercicio(ejercicio_base["nombre"], ejercicio_base["grupo"], ejercicio_base["tipo"],
                           ejercicio_base["equipo"], ejercicio_base["mancuernas"] or 2, rep_min, rep_max)


def cargar_base(conexion, modo_id: int, base: list[dict] = BASE, version: str = VERSION) -> int:
    """Agrega a la base de datos los ejercicios de la base que aún no están. Devuelve cuántos agregó.

    Solo trabaja si la versión de la base cambió (se anota en `ajustes`): así no reescribe
    cientos de ejercicios cada vez que se abre la app. Nunca toca tus 38 ni los provisionales.
    Los de la base que siguen en ella se conservan con lo que ajustaste (unidad, salto o modo);
    los que salieron de la base se borran con sus series (db.borrar_ejercicios_de_base).
    """
    if db.leer_ajuste(conexion, "version_base", "") == version:
        return 0
    db.borrar_ejercicios_de_base(conexion, [e["nombre"] for e in base])
    existentes = [e["nombre"] for e in db.listar_ejercicios(conexion)]
    nuevos = disponibles(existentes, base)
    for ejercicio_base in nuevos:
        db.guardar_ejercicio(conexion, modo_id=modo_id, video=video_de(ejercicio_base["nombre"]),
                             de_base=True, confirmar=False, **como_ejercicio(ejercicio_base))
    db.guardar_ajuste(conexion, "version_base", version)  # hace el commit de todo junto
    return len(nuevos)
