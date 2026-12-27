import pytest

from progresion import ConfigEjercicio, Serie, resumen_sesion, sugerir_proxima_sesion
from unidades import lb_a_kg

# Ejercicio de ejemplo: rango 8–12, sube de 2,5 en 2,5 kg.
CONFIG = ConfigEjercicio(rep_min=8, rep_max=12, incremento_kg=2.5)


def sesion(peso, reps, rir=2):
    """Atajo: sesion(60, [12, 12, 12]) -> 3 series de 60 kg con RIR 2."""
    return [Serie(peso, r, rir) for r in reps]


# ---------- Casos de PROYECTO.md ----------

def test_tope_en_todas_con_rir_2_sube_peso():
    s = sugerir_proxima_sesion([sesion(60, [12, 12, 12], rir=2)], CONFIG)
    assert s.accion == "subir"
    assert s.peso_kg == 62.5
    assert "12/12/12" in s.motivo


def test_dentro_del_rango_mantiene_peso():
    s = sugerir_proxima_sesion([sesion(60, [10, 9, 8])], CONFIG)
    assert s.accion == "mantener"
    assert s.peso_kg == 60


def test_cuatro_sesiones_sin_mejora_marca_estancado():
    historial = [sesion(60, [10, 9, 8])] * 5  # 4 sesiones seguidas sin mejorar a la anterior
    s = sugerir_proxima_sesion(historial, CONFIG)
    assert s.accion == "estancado"


# ---------- Casos borde decididos ----------

def test_tope_con_rir_0_no_sube():
    s = sugerir_proxima_sesion([sesion(60, [12, 12, 12], rir=0)], CONFIG)
    assert s.accion == "mantener"
    assert s.peso_kg == 60


def test_tope_con_rir_alto_tambien_sube():
    s = sugerir_proxima_sesion([sesion(60, [12, 12, 12], rir=4)], CONFIG)
    assert s.accion == "subir"


def test_una_serie_rir_0_en_el_tope_no_sube():
    ultima = [Serie(60, 12, 2), Serie(60, 12, 1), Serie(60, 12, 0)]
    s = sugerir_proxima_sesion([ultima], CONFIG)
    assert s.accion == "mantener"


def test_bajo_el_minimo_una_vez_mantiene():
    historial = [sesion(60, [12, 12, 12]), sesion(62.5, [7, 6, 6])]
    s = sugerir_proxima_sesion(historial, CONFIG)
    assert s.accion == "mantener"
    assert s.peso_kg == 62.5
    assert "bajo el mínimo" in s.motivo


def test_bajo_el_minimo_dos_veces_vuelve_al_peso_anterior():
    historial = [sesion(60, [12, 12, 12]), sesion(62.5, [7, 6, 6]), sesion(62.5, [7, 7, 6])]
    s = sugerir_proxima_sesion(historial, CONFIG)
    assert s.accion == "bajar"
    assert s.peso_kg == 60


def test_solo_cuenta_la_primera_serie_para_el_minimo():
    # La primera serie llega al mínimo (8): las demás bajan por fatiga, no es para bajar.
    historial = [sesion(60, [12, 12, 12]), sesion(62.5, [8, 7, 6]), sesion(62.5, [8, 7, 6])]
    s = sugerir_proxima_sesion(historial, CONFIG)
    assert s.accion == "mantener"
    assert s.peso_kg == 62.5


def test_bajo_el_minimo_dos_veces_sin_peso_anterior_baja_un_incremento():
    historial = [sesion(62.5, [7, 6, 6]), sesion(62.5, [7, 7, 6])]
    s = sugerir_proxima_sesion(historial, CONFIG)
    assert s.accion == "bajar"
    assert s.peso_kg == 60


def test_tres_sesiones_sin_mejora_aun_no_es_estancamiento():
    historial = [sesion(60, [10, 9, 8])] * 4  # solo 3 sesiones sin mejora
    s = sugerir_proxima_sesion(historial, CONFIG)
    assert s.accion == "mantener"


def test_una_mejora_reinicia_el_estancamiento():
    historial = [sesion(60, [10, 9, 8])] * 3 + [sesion(60, [10, 10, 8])] + [sesion(60, [10, 10, 8])] * 2
    s = sugerir_proxima_sesion(historial, CONFIG)
    assert s.accion == "mantener"


def test_bajar_de_peso_reinicia_el_conteo_de_estancamiento():
    # 3 sesiones iguales con 60, después baja a 55 y repite: antes de la regla nueva
    # contaba 4 "sin mejora" (incluida la bajada) y marcaba estancado.
    historial = [sesion(60, [10, 9, 8])] * 3 + [sesion(55, [10, 9, 8])] * 2
    s = sugerir_proxima_sesion(historial, CONFIG)
    assert s.accion == "mantener"


def test_despues_de_bajar_puede_volver_a_estancarse():
    # Desde la bajada (55) hay 4 sesiones seguidas sin mejora: sí es estancamiento.
    historial = [sesion(60, [10, 9, 8])] + [sesion(55, [10, 9, 8])] * 5
    s = sugerir_proxima_sesion(historial, CONFIG)
    assert s.accion == "estancado"


def test_incremento_de_mancuerna_en_lb():
    # 5 lb = 2,268 kg; los pesos se guardan en kg.
    config = ConfigEjercicio(rep_min=8, rep_max=12, incremento_kg=2.268)
    s = sugerir_proxima_sesion([sesion(11.34, [12, 12, 12])], config)
    assert s.peso_kg == pytest.approx(13.61, abs=0.01)


def test_motivo_en_la_unidad_del_ejercicio():
    # Polea en lb: 15 lb guardadas en kg, incremento de 10 lb.
    config = ConfigEjercicio(rep_min=10, rep_max=12, incremento_kg=lb_a_kg(10), unidad="lb")
    s = sugerir_proxima_sesion([sesion(lb_a_kg(15), [12, 12, 12])], config)
    assert s.accion == "subir"
    assert "Sube 10 lb" in s.motivo
    assert "kg" not in s.motivo
    assert s.peso_kg == pytest.approx(lb_a_kg(25), abs=0.01)  # se sigue guardando en kg


def test_resumen_sesion():
    ultima = [Serie(60, 10, 2), Serie(60, 9, 2), Serie(60, 8, 4)]
    assert resumen_sesion(ultima) == "60 kg × 10/9/8 · RIR 2/2/4+"
    assert resumen_sesion(sesion(lb_a_kg(15), [12, 11])) == "6,8 kg × 12/11 · RIR 2/2"
    assert resumen_sesion(sesion(lb_a_kg(15), [12, 11]), "lb") == "15 lb × 12/11 · RIR 2/2"


def test_sin_historial_da_error():
    with pytest.raises(ValueError):
        sugerir_proxima_sesion([], CONFIG)


# ---------- Repeticiones con que se prellena el formulario ----------

from progresion import repeticiones_iniciales

ANTERIOR = [Serie(60, 9, 1), Serie(60, 8, 1), Serie(60, 7, 1)]


def test_reps_iniciales_con_series_hoy_usa_la_ultima_de_hoy():
    assert repeticiones_iniciales([Serie(60, 10, 2), Serie(60, 8, 1)], ANTERIOR, "mantener", 6) == 8


def test_reps_iniciales_usa_la_primera_serie_de_la_vez_anterior():
    assert repeticiones_iniciales([], ANTERIOR, "estancado", 6) == 9  # no la última (7)


@pytest.mark.parametrize("accion", ["subir", "bajar"])
def test_reps_iniciales_al_cambiar_de_peso_parte_en_el_minimo(accion):
    # Antes, tras «bajar» quedaba en 4 con rango 6–10.
    assert repeticiones_iniciales([], [Serie(7.5, 5, 1), Serie(7.5, 4, 1)], accion, 6) == 6


def test_reps_iniciales_primera_vez():
    assert repeticiones_iniciales([], None, None, 8) == 8
