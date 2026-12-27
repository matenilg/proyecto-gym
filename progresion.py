"""Regla de progresión (v1): doble progresión, modo hipertrofia.

Lógica pura: no sabe nada de la interfaz ni de la base de datos.
Todos los pesos están en kg.
"""

from dataclasses import dataclass

from unidades import formatear_peso

SESIONES_PARA_ESTANCAMIENTO = 4


@dataclass
class Serie:
    peso_kg: float
    repeticiones: int
    rir: int


@dataclass
class ConfigEjercicio:
    rep_min: int
    rep_max: int
    incremento_kg: float
    rir_min: int = 1  # RIR mínimo para subir de peso (RIR 4+ también sube: peso liviano)
    unidad: str = "kg"  # solo para escribir el motivo; los cálculos son siempre en kg


@dataclass
class Sugerencia:
    accion: str  # "subir", "mantener", "bajar" o "estancado"
    peso_kg: float
    motivo: str


# Una sesión es la lista de series efectivas de un ejercicio en un día.
Sesion = list[Serie]


# ---------- Funciones de apoyo ----------


def peso_de_sesion(sesion: Sesion) -> float:
    # Se asume el mismo peso en todas las series; si no, manda el más alto.
    return max(serie.peso_kg for serie in sesion)


def repeticiones_texto(sesion: Sesion) -> str:
    """[12, 11, 10] -> '12/11/10'."""
    return "/".join(str(serie.repeticiones) for serie in sesion)


def resumen_sesion(sesion: Sesion, unidad: str = "kg") -> str:
    """'60 kg × 10/9/8 · RIR 2/2/1' (el RIR 4 se muestra como 4+)."""
    rirs = "/".join("4+" if serie.rir >= 4 else str(serie.rir) for serie in sesion)
    peso = formatear_peso(peso_de_sesion(sesion), unidad)
    return f"{peso} × {repeticiones_texto(sesion)} · RIR {rirs}"


def total_repeticiones(sesion: Sesion) -> int:
    return sum(serie.repeticiones for serie in sesion)


def todas_en_el_tope(sesion: Sesion, config: ConfigEjercicio) -> bool:
    return all(serie.repeticiones >= config.rep_max for serie in sesion)


def primera_bajo_el_minimo(sesion: Sesion, config: ConfigEjercicio) -> bool:
    # Solo cuenta la primera serie: las siguientes bajan por fatiga.
    # Si ni la primera llega al mínimo, el peso está muy alto.
    return sesion[0].repeticiones < config.rep_min


def hubo_mejora(anterior: Sesion, actual: Sesion) -> bool:
    """Mejora = más peso, o el mismo peso con más repeticiones totales."""
    peso_anterior = peso_de_sesion(anterior)
    peso_actual = peso_de_sesion(actual)
    if peso_actual > peso_anterior:
        return True
    if peso_actual == peso_anterior:
        return total_repeticiones(actual) > total_repeticiones(anterior)
    return False


def desde_la_ultima_bajada(historial: list[Sesion]) -> list[Sesion]:
    """Las sesiones desde la última vez que bajó el peso (incluida esa). Si nunca bajó, todas."""
    for i in range(len(historial) - 1, 0, -1):
        if peso_de_sesion(historial[i]) < peso_de_sesion(historial[i - 1]):
            return historial[i:]
    return historial


def esta_estancado(historial: list[Sesion]) -> bool:
    """True si las últimas N sesiones no mejoraron respecto a la anterior a cada una.

    Bajar de peso reinicia el conteo: es una decisión, no una falta de progreso.
    """
    historial = desde_la_ultima_bajada(historial)
    if len(historial) < SESIONES_PARA_ESTANCAMIENTO + 1:
        return False
    ultimas = historial[-(SESIONES_PARA_ESTANCAMIENTO + 1):]
    return not any(
        hubo_mejora(ultimas[i], ultimas[i + 1])
        for i in range(SESIONES_PARA_ESTANCAMIENTO)
    )


def peso_previo_menor(historial: list[Sesion], peso_actual: float,
                      config: ConfigEjercicio) -> float:
    """El último peso usado que fue menor al actual (si no hay, actual - incremento)."""
    for sesion in reversed(historial):
        peso = peso_de_sesion(sesion)
        if peso < peso_actual:
            return peso
    return round(peso_actual - config.incremento_kg, 2)


# ---------- Función principal ----------

def sugerir_proxima_sesion(historial: list[Sesion],
                           config: ConfigEjercicio) -> Sugerencia:
    """Sugiere qué hacer la próxima sesión, a partir del historial (de más antigua a más reciente)."""
    if not historial:
        raise ValueError("No hay sesiones registradas para este ejercicio.")

    ultima = historial[-1]
    peso = peso_de_sesion(ultima)
    reps = repeticiones_texto(ultima)
    rango = f"rango {config.rep_min}–{config.rep_max}"

    def fmt(peso_kg: float) -> str:  # peso en la unidad del ejercicio, para el motivo
        return formatear_peso(peso_kg, config.unidad)

    # Regla 1: tope del rango en todas las series, sin llegar al fallo -> subir.
    if todas_en_el_tope(ultima, config):
        if all(serie.rir >= config.rir_min for serie in ultima):
            nuevo_peso = round(peso + config.incremento_kg, 2)
            return Sugerencia(
                "subir", nuevo_peso,
                f"Sube {fmt(config.incremento_kg)}: hiciste {reps} "
                f"con al menos {config.rir_min} RIR en cada serie ({rango}).",
            )

    # Regla 4: la primera serie quedó bajo el mínimo del rango.
    if primera_bajo_el_minimo(ultima, config):
        penultima = historial[-2] if len(historial) >= 2 else None
        if (penultima is not None
                and peso_de_sesion(penultima) == peso
                and primera_bajo_el_minimo(penultima, config)):
            peso_bajo = peso_previo_menor(historial, peso, config)
            return Sugerencia(
                "bajar", peso_bajo,
                f"Vuelve a {fmt(peso_bajo)}: dos sesiones seguidas "
                f"bajo el mínimo con {fmt(peso)} (última: {reps}, {rango}).",
            )
        return Sugerencia(
            "mantener", peso,
            f"Mantén {fmt(peso)} una sesión más: hiciste {reps}, "
            f"la primera serie quedó bajo el mínimo del {rango}. Si se repite, toca bajar.",
        )

    # Regla 5: estancamiento.
    if esta_estancado(historial):
        return Sugerencia(
            "estancado", peso,
            f"{SESIONES_PARA_ESTANCAMIENTO} sesiones seguidas sin mejora. "
            "Revisa sueño, comida y descanso, o baja un poco el peso.",
        )

    # Regla 3: llegó al tope pero al fallo (RIR 0) -> mantener.
    if todas_en_el_tope(ultima, config):
        return Sugerencia(
            "mantener", peso,
            f"Mantén {fmt(peso)}: llegaste al tope ({reps}) pero al fallo. "
            f"Sube cuando lo logres con al menos {config.rir_min} RIR.",
        )

    # Regla 2: dentro del rango -> mantener y sumar repeticiones.
    return Sugerencia(
        "mantener", peso,
        f"Mantén {fmt(peso)} e intenta sumar repeticiones: "
        f"hiciste {reps} ({rango}).",
    )


def repeticiones_iniciales(series_de_hoy: list[Serie], sesion_anterior: Sesion | None,
                           accion: str | None, rep_min: int) -> int:
    """Con cuántas repeticiones se prellena el formulario.

    - Ya hay series hoy: las de la última de hoy (la siguiente suele parecerse).
    - La sugerencia cambia el peso (subir o bajar): el mínimo del rango, porque el ciclo parte de nuevo.
    - Si no: las de la PRIMERA serie de la sesión anterior, que es la más fresca
      (las siguientes bajan por cansancio).
    - Sin historial: el mínimo del rango.
    """
    if series_de_hoy:
        return series_de_hoy[-1].repeticiones
    if accion in ("subir", "bajar") or not sesion_anterior:
        return rep_min
    return sesion_anterior[0].repeticiones
