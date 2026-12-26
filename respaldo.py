"""Respaldo de la base de datos: descargar una copia y restaurarla.

Importante en el teléfono: los datos viven solo en el navegador. Si se borran los datos
de Chrome, sin respaldo se pierde todo.
"""

import os
import shutil
import sqlite3
import tempfile

TABLAS_REQUERIDAS = {"modos", "ejercicios", "sesiones", "series"}


def nombre_archivo(fecha_iso: str) -> str:
    return f"gym_respaldo_{fecha_iso}.db"


def exportar(ruta: str) -> bytes:
    """Bytes de una copia consistente de la base (usa la API de respaldo de SQLite)."""
    with tempfile.TemporaryDirectory() as carpeta:
        copia = os.path.join(carpeta, "copia.db")
        origen = sqlite3.connect(ruta)
        destino = sqlite3.connect(copia)
        origen.backup(destino)  # copia la base completa, aunque esté en uso
        origen.close()
        destino.close()
        with open(copia, "rb") as archivo:
            return archivo.read()


def es_respaldo_valido(datos: bytes) -> bool:
    """True si los bytes son una base SQLite con las tablas de esta app."""
    if not datos.startswith(b"SQLite format 3\x00"):  # firma de todo archivo SQLite
        return False
    with tempfile.TemporaryDirectory() as carpeta:
        ruta = os.path.join(carpeta, "prueba.db")
        with open(ruta, "wb") as archivo:
            archivo.write(datos)
        conexion = sqlite3.connect(ruta)
        try:
            tablas = {fila[0] for fila in conexion.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'")}
        except sqlite3.DatabaseError:
            return False
        finally:
            conexion.close()
    return TABLAS_REQUERIDAS <= tablas  # <= entre conjuntos: "está contenido en"


def restaurar(ruta: str, datos: bytes) -> str | None:
    """Reemplaza la base por el respaldo. Antes guarda una copia de la actual.

    Devuelve la ruta de esa copia (o None si no había base). La conexión a `ruta`
    debe estar cerrada antes de llamar a esta función.
    """
    if not es_respaldo_valido(datos):
        raise ValueError("El archivo no es un respaldo válido de esta app.")
    copia_anterior = None
    if os.path.exists(ruta):
        copia_anterior = ruta + ".antes_de_restaurar"
        shutil.copyfile(ruta, copia_anterior)
    with open(ruta, "wb") as archivo:
        archivo.write(datos)
    return copia_anterior
