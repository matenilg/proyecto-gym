"""Búsqueda en la base grande de ejercicios (Fase 3), para llenar «➕ Agregar ejercicio».

Los datos están en base_ejercicios_datos.py (generado por herramientas/generar_base_ejercicios.py).
"""

from urllib.parse import quote_plus

from base_ejercicios_datos import BASE
from nuevo_ejercicio import clave

# Rango inicial al elegir un ejercicio de la base: el mismo criterio de tus ejercicios
# (compuestos 6–10, aislados 10–12). Se puede cambiar en el formulario.
RANGO_SUGERIDO = {"compuesto": (6, 10), "aislado": (10, 12)}


def video_de(nombre: str) -> str:
    """Link de búsqueda en YouTube: siempre funciona, sin depender de un video puntual que pueda borrarse."""
    return "https://www.youtube.com/results?search_query=" + quote_plus(f"{nombre} técnica")


def disponibles(nombres_existentes: list[str], base: list[dict] = BASE) -> list[dict]:
    """La base sin los ejercicios que ya tienes (mismo nombre, sin importar tildes ni mayúsculas)."""
    tuyos = {clave(nombre) for nombre in nombres_existentes}
    return [e for e in base if clave(e["nombre"]) not in tuyos]


def buscar(texto: str, base: list[dict] = BASE) -> list[dict]:
    """Los ejercicios que tienen TODAS las palabras buscadas, en el nombre (español o inglés) o el músculo.

    Sin tildes ni mayúsculas: «cuadriceps», «Cuádriceps» y «quadriceps» encuentran lo mismo.
    """
    palabras = clave(texto).split()
    if not palabras:
        return []

    def coincide(ejercicio):
        donde = clave(f"{ejercicio['nombre']} {ejercicio['nombre_en']} {ejercicio['musculo']}")
        return all(palabra in donde for palabra in palabras)

    return [e for e in base if coincide(e)]


def etiqueta(ejercicio: dict) -> str:
    return f"{ejercicio['nombre']} · {ejercicio['musculo']} · {ejercicio['equipo']}"
