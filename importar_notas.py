"""Importar entrenamientos copiados desde la app de notas del celular.

Formato (una fecha y debajo los ejercicios de ese día):

    22/12
    Banca 60x10, 60x9, 60x8@1
    Pullover 40x12
    Remo 60x10x3          <- "x3" al final = 3 series iguales

- Serie: peso x repeticiones, con RIR opcional (@2). Sin RIR se asume RIR_POR_DEFECTO.
- El peso va en la unidad del ejercicio; se puede forzar con "kg" o "lb" (20kg x12).
- El nombre puede ser corto y sin tildes: "banca", "bulgara", "pull up".
"""

import datetime
import re
import unicodedata
from dataclasses import dataclass

import db
from progresion import Serie
from unidades import a_kg

RIR_POR_DEFECTO = 2

FECHA = re.compile(r"^\s*(\d{1,2})[/-](\d{1,2})(?:[/-](\d{2}|\d{4}))?\s*:?\s*$")
SERIE = re.compile(
    r"(\d+(?:[.,]\d+)?)\s*(kg|lb)?\s*[x×]\s*(\d+)"  # peso [unidad] x reps
    r"(?:\s*@\s*(\d+)\+?)?"                        # @RIR (opcional)
    r"(?:\s*[x×]\s*(\d+))?",                       # x3 = cantidad de series (opcional)
    re.IGNORECASE,
)


@dataclass
class Registro:
    fecha: str  # 'AAAA-MM-DD'
    ejercicio_id: int
    nombre: str
    series: list[Serie]
    rir_asumido: bool  # True si alguna serie no traía RIR


@dataclass
class ErrorLinea:
    numero_linea: int
    texto: str
    mensaje: str


def normalizar(texto: str) -> str:
    """'Sentadilla Búlgara' -> 'sentadillabulgara' (sin tildes, mayúsculas ni símbolos)."""
    sin_tildes = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return "".join(c for c in sin_tildes.lower() if c.isalnum())


def buscar_ejercicio(nombre: str, ejercicios: list[dict]) -> tuple[dict | None, str]:
    """El ejercicio cuyo nombre contiene al de la nota. Devuelve (ejercicio, mensaje de error)."""
    buscado = normalizar(nombre)
    exactos = [e for e in ejercicios if normalizar(e["nombre"]) == buscado]
    if exactos:
        return exactos[0], ""
    candidatos = [e for e in ejercicios if buscado and buscado in normalizar(e["nombre"])]
    if len(candidatos) == 1:
        return candidatos[0], ""
    # Con la base grande, «banca» calza con muchos: si solo uno es TUYO (no de la base), es ese.
    tuyos = [e for e in candidatos if not e.get("de_base")]
    if len(tuyos) == 1:
        return tuyos[0], ""
    candidatos = tuyos or candidatos
    if not candidatos:
        return None, f"No reconozco el ejercicio '{nombre}'."
    nombres = ", ".join(e["nombre"] for e in candidatos[:5]) + (", …" if len(candidatos) > 5 else "")
    return None, f"'{nombre}' calza con varios ejercicios ({nombres}). Escribe más del nombre."


def leer_fecha(linea: str, hoy: datetime.date) -> datetime.date | None:
    coincidencia = FECHA.match(linea)
    if not coincidencia:
        return None
    dia, mes, anio = coincidencia.groups()
    if anio is None:
        fecha = datetime.date(hoy.year, int(mes), int(dia))
        if fecha > hoy:  # una fecha "futura" sin año es del año pasado
            fecha = fecha.replace(year=hoy.year - 1)
        return fecha
    anio = int(anio)
    return datetime.date(anio + 2000 if anio < 100 else anio, int(mes), int(dia))


def interpretar(texto: str, ejercicios: list[dict], hoy: datetime.date
                ) -> tuple[list[Registro], list[ErrorLinea]]:
    """Lee el texto pegado. No guarda nada: devuelve lo que entendió y lo que no."""
    registros: list[Registro] = []
    errores: list[ErrorLinea] = []
    fecha_actual = None

    for numero, linea in enumerate(texto.splitlines(), start=1):
        if not linea.strip():
            continue

        try:
            fecha = leer_fecha(linea, hoy)
        except ValueError:  # p. ej. 31/02
            errores.append(ErrorLinea(numero, linea, "Fecha inválida."))
            continue
        if fecha is not None:
            fecha_actual = fecha
            continue

        primera = SERIE.search(linea)
        if primera is None:
            errores.append(ErrorLinea(numero, linea, "No encontré series (formato: peso x reps, ej. 60x10)."))
            continue
        if fecha_actual is None:
            errores.append(ErrorLinea(numero, linea, "Falta una línea con la fecha antes (ej. 22/12)."))
            continue

        nombre = linea[:primera.start()].strip(" :-\t")
        ejercicio, mensaje = buscar_ejercicio(nombre, ejercicios)
        if ejercicio is None:
            errores.append(ErrorLinea(numero, linea, mensaje or "Falta el nombre del ejercicio."))
            continue

        series, rir_asumido = [], False
        for peso, unidad, reps, rir, veces in SERIE.findall(linea[primera.start():]):
            peso_kg = a_kg(float(peso.replace(",", ".")), unidad.lower() or ejercicio["unidad_ingreso"])
            if not rir:
                rir_asumido = True
            serie = Serie(peso_kg, int(reps), int(rir) if rir else RIR_POR_DEFECTO)
            series.extend([serie] * (int(veces) if veces else 1))

        registros.append(Registro(fecha_actual.isoformat(), ejercicio["id"], ejercicio["nombre"],
                                  series, rir_asumido))
    return registros, errores


def importar(conexion, registros: list[Registro]) -> tuple[int, int]:
    """Guarda los registros. Si ese ejercicio ya tiene series ese día, lo salta (no duplica).

    Devuelve (importados, omitidos).
    """
    importados = omitidos = 0
    for registro in registros:
        sesion_id = db.buscar_sesion(conexion, registro.fecha)
        if sesion_id and db.series_de_sesion(conexion, sesion_id, registro.ejercicio_id):
            omitidos += 1
            continue
        sesion_id = db.sesion_de_fecha(conexion, registro.fecha)
        for serie in registro.series:
            db.registrar_serie(conexion, sesion_id, registro.ejercicio_id,
                               serie.peso_kg, serie.repeticiones, serie.rir)
        importados += 1
    return importados, omitidos
