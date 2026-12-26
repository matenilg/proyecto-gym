import pytest

from metricas import e1rm_serie, e1rm_sesion, epley, peso_corporal_para, progreso_1rm
from progresion import Serie


# ---------- Fórmula de Epley ----------

def test_epley():
    assert epley(100, 10) == pytest.approx(133.33, abs=0.01)  # 100 x (1 + 10/30)


def test_epley_con_una_repeticion_es_el_mismo_peso():
    assert epley(100, 1) == 100


# ---------- Por serie ----------

def test_rir_cuenta_como_repeticiones_que_faltaban():
    # 100 x 8 con RIR 2 ~ 10 repeticiones al fallo.
    assert e1rm_serie(Serie(100, 8, 2)) == pytest.approx(epley(100, 10))


def test_sin_ajustar_por_rir():
    assert e1rm_serie(Serie(100, 8, 2), ajustar_rir=False) == pytest.approx(epley(100, 8))


def test_dos_mancuernas_usa_el_peso_total():
    # 20 kg por mancuerna, 2 mancuernas = 40 kg.
    assert e1rm_serie(Serie(20, 10, 0), factor=2) == pytest.approx(epley(40, 10))


def test_peso_corporal_mas_lastre():
    # Pull-up: 64 kg de peso corporal + 5 kg de lastre.
    assert e1rm_serie(Serie(5, 8, 0), carga_extra_kg=64) == pytest.approx(epley(69, 8))


def test_la_sesion_usa_la_mejor_serie():
    sesion = [Serie(100, 10, 0), Serie(100, 8, 0), Serie(105, 6, 0)]
    assert e1rm_sesion(sesion) == pytest.approx(epley(100, 10))


# ---------- Peso corporal de referencia ----------

HISTORIAL_PC = [("2026-12-01", 63.8), ("2026-12-15", 64.2)]


def test_peso_corporal_mas_reciente_anterior_o_igual():
    assert peso_corporal_para("2026-12-10", HISTORIAL_PC) == 63.8
    assert peso_corporal_para("2026-12-15", HISTORIAL_PC) == 64.2
    assert peso_corporal_para("2026-12-20", HISTORIAL_PC) == 64.2


def test_si_no_hay_anterior_usa_el_primero():
    assert peso_corporal_para("2026-11-20", HISTORIAL_PC) == 63.8


def test_sin_registros_de_peso_corporal():
    assert peso_corporal_para("2026-12-10", []) is None


# ---------- Progreso para el gráfico ----------

SESIONES = [("2026-12-03", [Serie(5, 8, 2)]), ("2026-12-17", [Serie(7.5, 8, 2)])]


def test_progreso_1rm_con_peso_corporal():
    pull_up = {"mancuernas": 0, "suma_peso_corporal": 1}
    puntos = progreso_1rm(SESIONES, pull_up, HISTORIAL_PC)
    assert [p["fecha"] for p in puntos] == ["2026-12-03", "2026-12-17"]
    assert puntos[0]["e1rm_kg"] == pytest.approx(epley(63.8 + 5, 10))
    assert puntos[1]["e1rm_kg"] == pytest.approx(epley(64.2 + 7.5, 10))


def test_progreso_1rm_sin_peso_corporal_registrado_queda_vacio():
    pull_up = {"mancuernas": 0, "suma_peso_corporal": 1}
    assert progreso_1rm(SESIONES, pull_up, []) == []


def test_progreso_1rm_ejercicio_normal_no_necesita_peso_corporal():
    banca = {"mancuernas": 0, "suma_peso_corporal": 0}
    puntos = progreso_1rm([("2026-12-03", [Serie(60, 10, 0)])], banca, [])
    assert puntos[0]["e1rm_kg"] == pytest.approx(80)  # 60 x (1 + 10/30)


# ---------- Hora de la sesión ----------

from datetime import datetime, timezone

from metricas import hora_local, resumen_horario


def test_hora_local_chile_de_noche_sigue_siendo_el_mismo_dia():
    utc = datetime(2026, 12, 27, 0, 30, tzinfo=timezone.utc)  # 21:30 del 26 en Chile (UTC-3)
    local = hora_local(utc, 180)
    assert (local.date().isoformat(), local.strftime("%H:%M")) == ("2026-12-26", "21:30")


def test_hora_local_sin_desfase_usa_la_del_equipo():
    utc = datetime(2026, 12, 27, 0, 30, tzinfo=timezone.utc)
    assert hora_local(utc, None) == utc.astimezone()


def test_resumen_horario():
    assert resumen_horario(["18:05", "18:40", "19:17"]) == "18:05 – 19:17 · 1 h 12 min"
    assert resumen_horario(["18:05", "18:50"]) == "18:05 – 18:50 · 45 min"
    assert resumen_horario(["18:05"]) == "desde las 18:05"
    assert resumen_horario([]) is None