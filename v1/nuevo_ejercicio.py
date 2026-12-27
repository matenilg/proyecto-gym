"""Agregar ejercicios desde la app: armar, validar y proponer. Lógica pura (sin Streamlit).

Flujo (opción C):
1. En la app (teléfono o PC) se agrega el ejercicio como PROVISIONAL: se puede usar ese mismo día.
2. El botón "Proponer" abre un issue de GitHub ya escrito con la línea para configuracion.py.
3. En una sesión con Claude: aceptar = pegar la línea en configuracion.py (deja de ser provisional,
   conserva sus series porque se guarda por nombre); rechazar = cerrar el issue y borrarlo en la app.
"""

import json
import re
import unicodedata
from urllib.parse import quote, urlencode

from configuracion import INC_BARRA, INC_LASTRE, INC_MANCUERNA, INC_POLEA_MAQUINA
from unidades import kg_a_lb

REPOSITORIO = "https://github.com/matenilg/proyecto-gym"

# Equipo -> cómo se registra. El nombre de la constante es para escribir la línea de configuracion.py.
EQUIPOS = {
    "Barra": {"constante": "INC_BARRA", "incremento_kg": INC_BARRA,
              "unidad_ingreso": "kg", "suma_peso_corporal": False},
    "Mancuernas": {"constante": "INC_MANCUERNA", "incremento_kg": INC_MANCUERNA,
                   "unidad_ingreso": "lb", "suma_peso_corporal": False},
    "Polea o máquina": {"constante": "INC_POLEA_MAQUINA", "incremento_kg": INC_POLEA_MAQUINA,
                        "unidad_ingreso": "lb", "suma_peso_corporal": False},
    "Peso corporal + lastre": {"constante": "INC_LASTRE", "incremento_kg": INC_LASTRE,
                               "unidad_ingreso": "kg", "suma_peso_corporal": True},
}

GRUPOS = {"push": "Push (empuje)", "pull": "Pull (tirón)", "legs": "Legs (piernas)", "core": "Core"}

_ID_YOUTUBE = r"([A-Za-z0-9_-]{11})"
_FORMAS_YOUTUBE = [
    rf"youtube\.com/watch\?(?:.*&)?v={_ID_YOUTUBE}",
    rf"youtu\.be/{_ID_YOUTUBE}",
    rf"youtube\.com/shorts/{_ID_YOUTUBE}",
]


def limpiar_nombre(nombre: str) -> str:
    """Sin espacios de más: '  Press   Arnold ' -> 'Press Arnold'."""
    return " ".join(nombre.split())


def clave(nombre: str) -> str:
    """Para comparar nombres: sin tildes, sin mayúsculas, sin espacios de más."""
    sin_tildes = unicodedata.normalize("NFKD", limpiar_nombre(nombre)).encode("ascii", "ignore").decode()
    return sin_tildes.lower()


def normalizar_video(texto: str) -> str | None:
    """Cualquier link de YouTube (normal, youtu.be del botón Compartir, Shorts) -> formato estándar.

    Un link de búsqueda de YouTube (los de la base grande) se acepta tal cual.

    '' -> None (el video es opcional). Lanza ValueError si no es un link de YouTube.
    """
    texto = texto.strip()
    if not texto:
        return None
    if re.match(r"https://(www\.|m\.)?youtube\.com/results\?search_query=\S+$", texto):
        return texto.replace("://m.", "://www.").replace("://youtube.", "://www.youtube.")  # búsqueda (base grande)
    for forma in _FORMAS_YOUTUBE:
        coincidencia = re.search(forma, texto)
        if coincidencia:
            return f"https://www.youtube.com/watch?v={coincidencia.group(1)}"
    raise ValueError("El video debe ser un link de YouTube.")


def armar_ejercicio(nombre: str, grupo: str, tipo: str, equipo: str, mancuernas: int,
                    rep_min: int, rep_max: int) -> dict:
    """Un dict con el mismo formato que EJERCICIOS en configuracion.py."""
    datos = EQUIPOS[equipo]
    ejercicio = {
        "nombre": limpiar_nombre(nombre),
        "rep_min": int(rep_min),
        "rep_max": int(rep_max),
        "incremento_kg": datos["incremento_kg"],
        "unidad_ingreso": datos["unidad_ingreso"],
        "mancuernas": int(mancuernas) if equipo == "Mancuernas" else 0,
        "tipo": tipo,
        "grupo": grupo,
    }
    if datos["suma_peso_corporal"]:
        ejercicio["suma_peso_corporal"] = True
    return ejercicio


def validar(ejercicio: dict, nombres_existentes: list[str], rango_modo: tuple[int, int]) -> list[str]:
    """Lista de errores; vacía si se puede guardar."""
    errores = []
    if len(ejercicio["nombre"]) < 3:
        errores.append("Escribe el nombre del ejercicio (mínimo 3 letras).")
    else:
        parecido = next((n for n in nombres_existentes if clave(n) == clave(ejercicio["nombre"])), None)
        if parecido:
            errores.append(f"Ya existe «{parecido}».")
    modo_min, modo_max = rango_modo
    if not (modo_min <= ejercicio["rep_min"] <= ejercicio["rep_max"] <= modo_max):
        errores.append(f"El rango debe ir de menor a mayor y quedar dentro de {modo_min}–{modo_max} reps.")
    if ejercicio["grupo"] not in GRUPOS:
        errores.append("Elige un grupo.")
    return errores


def equipo_de(ejercicio: dict) -> str:
    """El equipo, deducido de cómo se registra el ejercicio."""
    if ejercicio.get("suma_peso_corporal"):
        return "Peso corporal + lastre"
    if ejercicio["mancuernas"] > 0:
        return "Mancuernas"
    return "Polea o máquina" if ejercicio["unidad_ingreso"] == "lb" else "Barra"


def _salto_como_texto(ejercicio: dict) -> str:
    """El salto como se escribe en configuracion.py: la constante de SU equipo, o el valor ajustado.

    (Solo la de su equipo: un salto de 2,5 kg en barra no debe leerse como INC_LASTRE.)
    """
    incremento_kg = ejercicio["incremento_kg"]
    datos = EQUIPOS[equipo_de(ejercicio)]
    if abs(datos["incremento_kg"] - incremento_kg) < 1e-9:
        return datos["constante"]
    if ejercicio["unidad_ingreso"] == "lb":  # ajustado en la app, en libras: legible (ej. lb_a_kg(7.5))
        return f"lb_a_kg({kg_a_lb(incremento_kg):g})"
    return f"{incremento_kg:g}"


def _texto(valor: str) -> str:
    """Un texto entre comillas, válido en Python aunque tenga comillas o barras: 'Press "A"' -> "Press \\"A\\""."""
    return json.dumps(valor, ensure_ascii=False)


def linea_configuracion(ejercicio: dict) -> str:
    """El texto para pegar en EJERCICIOS de configuracion.py, con el mismo estilo del archivo."""
    extra = ',\n     "suma_peso_corporal": True' if ejercicio.get("suma_peso_corporal") else ""
    return (
        f'    {{"nombre": {_texto(ejercicio["nombre"])}, "rep_min": {ejercicio["rep_min"]}, '
        f'"rep_max": {ejercicio["rep_max"]}, "incremento_kg": {_salto_como_texto(ejercicio)},\n'
        f'     "unidad_ingreso": "{ejercicio["unidad_ingreso"]}", "mancuernas": {ejercicio["mancuernas"]}, '
        f'"tipo": "{ejercicio["tipo"]}", "grupo": "{ejercicio["grupo"]}"{extra}}},'
    )


def linea_video(nombre: str, video: str | None) -> str:
    return f"    {_texto(nombre)}: {_texto(video)}," if video else f"    # (sin video para {nombre})"


def url_propuesta(ejercicio: dict, video: str | None) -> str:
    """Link que abre un issue de GitHub ya escrito (sin claves: usa tu sesión de GitHub)."""
    titulo = f"Nuevo ejercicio: {ejercicio['nombre']}"
    cuerpo = (
        "Propuesto desde la app.\n\n"
        f"- Grupo: {GRUPOS[ejercicio['grupo']]}\n"
        f"- Rango: {ejercicio['rep_min']}–{ejercicio['rep_max']} reps · {ejercicio['tipo']}\n"
        f"- Video: {video or 'sin video'}\n\n"
        "Para aceptarlo, en `configuracion.py`:\n\n"
        "En `EJERCICIOS`:\n```python\n" + linea_configuracion(ejercicio) + "\n```\n\n"
        "En `VIDEOS`:\n```python\n" + linea_video(ejercicio["nombre"], video) + "\n```\n"
    )
    return f"{REPOSITORIO}/issues/new?" + urlencode({"title": titulo, "body": cuerpo}, quote_via=quote)
