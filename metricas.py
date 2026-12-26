"""Métricas derivadas de las series: 1RM estimado (fórmula de Epley).

Lógica pura, sin interfaz ni base de datos. Todo en kg.

El 1RM estimado es eso, una estimación: se vuelve poco precisa sobre ~10 repeticiones.
Sirve para ver la TENDENCIA de un mismo ejercicio, no como número exacto.
"""

from progresion import Serie, Sesion


def epley(peso_kg: float, repeticiones: int) -> float:
    """1RM estimado = peso x (1 + reps / 30). Con 1 repetición, el 1RM es ese peso."""
    if repeticiones <= 1:
        return peso_kg
    return peso_kg * (1 + repeticiones / 30)


def e1rm_serie(serie: Serie, carga_extra_kg: float = 0, factor: int = 1,
               ajustar_rir: bool = True) -> float:
    """1RM estimado de una serie.

    - factor: 2 si se usan dos mancuernas (se registra el peso de una).
    - carga_extra_kg: peso corporal, en ejercicios donde se registra solo el lastre.
    - ajustar_rir: Epley supone series al fallo; con RIR 2, hiciste 8 pero podías 10.
      Se usan reps + RIR como "repeticiones al fallo".
    """
    carga = serie.peso_kg * factor + carga_extra_kg
    repeticiones = serie.repeticiones + (serie.rir if ajustar_rir else 0)
    return epley(carga, repeticiones)


def e1rm_sesion(sesion: Sesion, carga_extra_kg: float = 0, factor: int = 1,
                ajustar_rir: bool = True) -> float:
    """El de la mejor serie de la sesión."""
    return max(e1rm_serie(s, carga_extra_kg, factor, ajustar_rir) for s in sesion)


def peso_corporal_para(fecha: str, historial: list[tuple[str, float]]) -> float | None:
    """Peso corporal a usar en esa fecha: el último registrado antes o ese día.

    Si no hay ninguno anterior, el primero registrado (mejor aproximación disponible).
    None si nunca se registró.
    """
    if not historial:
        return None
    anteriores = [peso for f, peso in historial if f <= fecha]
    return anteriores[-1] if anteriores else historial[0][1]


def progreso_1rm(sesiones: list[tuple[str, Sesion]], ejercicio: dict,
                 historial_peso_corporal: list[tuple[str, float]]) -> list[dict]:
    """Un punto por sesión: {"fecha", "e1rm_kg"}.

    En ejercicios con suma_peso_corporal, sin ningún peso corporal registrado no se
    puede calcular y devuelve [].
    """
    factor = 2 if ejercicio["mancuernas"] == 2 else 1
    puntos = []
    for fecha, series in sesiones:
        extra = 0
        if ejercicio["suma_peso_corporal"]:
            extra = peso_corporal_para(fecha, historial_peso_corporal)
            if extra is None:
                return []
        puntos.append({"fecha": fecha, "e1rm_kg": e1rm_sesion(series, extra, factor)})
    return puntos
