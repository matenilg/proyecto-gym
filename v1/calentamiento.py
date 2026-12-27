"""Series de calentamiento sugeridas antes de la primera serie de trabajo (Fase 3).

Esquema: 2 series de aproximación, al 40 % y al 80 % del peso de trabajo de hoy.
Ribeiro 2020: ese calentamiento progresivo (6 reps al 40 % y al 80 % de la carga de trabajo) rindió mejor
que uno con pocas reps y poco peso. Detalle en documentacion/FUENTES.md (PENDIENTE de revisión del usuario).

Solo se muestra: no se registra ni cuenta para la progresión.
"""

import math

BARRA_KG = 20.0  # barra olímpica (supuesto; ver pendientes)
ESQUEMA = [(0.4, 6), (0.8, 6)]  # (fracción del peso de trabajo, repeticiones)
REPS_SIN_LASTRE = 3  # dominadas/fondos con lastre: una serie corta sin lastre


def _hacia_abajo(peso_kg: float, salto_kg: float) -> float:
    """Al múltiplo del salto que no se pasa (con los discos o mancuernas que existen)."""
    return math.floor(round(peso_kg / salto_kg, 6)) * salto_kg


def series_calentamiento(peso_trabajo_kg: float, salto_kg: float, rep_min: int,
                         equipo: str, tipo: str) -> list[tuple[float, int]]:
    """Lista de (peso_kg, reps). Vacía si no corresponde.

    - Solo en compuestos (en aislados el primer ejercicio compuesto ya calentó la zona).
    - Barra: nunca menos que la barra sola.
    - Peso corporal + lastre: una serie sin lastre (peso 0 = solo el cuerpo).
    - La serie al 80 % no pasa de las reps mínimas del rango (en fuerza, 3).
    - Se descartan series repetidas o que igualen el peso de trabajo.
    """
    if tipo != "compuesto" or peso_trabajo_kg <= 0:
        return []
    if equipo == "Peso corporal + lastre":
        return [(0.0, REPS_SIN_LASTRE)]
    minimo = BARRA_KG if equipo == "Barra" else salto_kg
    series = []
    for fraccion, reps in ESQUEMA:
        peso = max(minimo, _hacia_abajo(peso_trabajo_kg * fraccion, salto_kg))
        if fraccion > 0.5:
            reps = min(reps, rep_min)
        anterior = series[-1][0] if series else 0.0
        if anterior + 1e-6 < peso < peso_trabajo_kg - 1e-6:
            series.append((peso, reps))
    return series


# Descanso después de cada serie de calentamiento (convención, sin estudio detrás; ver pendientes):
# corto entre las de calentamiento y un poco más antes de la primera serie de trabajo.
DESCANSO_ENTRE_SERIES_SEG = 60
DESCANSO_ANTES_DEL_TRABAJO_SEG = 90


def descanso_despues(indice: int, total: int) -> int:
    """Segundos de descanso después de la serie de calentamiento `indice` (desde 0) de `total`."""
    return DESCANSO_ANTES_DEL_TRABAJO_SEG if indice == total - 1 else DESCANSO_ENTRE_SERIES_SEG
