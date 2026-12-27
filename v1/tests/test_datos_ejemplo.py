import pytest

import db
from datos_ejemplo import ESCENARIOS, cargar_datos_ejemplo
from progresion import sugerir_proxima_sesion

ESPERADO = {
    "Press de banca": "subir",
    "Remo": "estancado",
    "Pull-up": "bajar",
    "Elevaciones laterales": "mantener",
    "Pull over": "mantener",
    "Curl bayesiano": "mantener",
    "Sentadilla búlgara": "subir",
    "Extensión de cuádriceps": "mantener",
}


@pytest.fixture
def conexion():
    con = db.conectar(":memory:")
    cargar_datos_ejemplo(con)
    yield con
    con.close()


def sugerencia_de(conexion, nombre):
    ejercicio_id = db.id_de_ejercicio(conexion, nombre)
    return sugerir_proxima_sesion(
        db.historial_de_ejercicio(conexion, ejercicio_id),
        db.config_de_ejercicio(conexion, ejercicio_id),
    )


def test_hay_escenario_para_cada_ejercicio():
    assert set(ESCENARIOS) == set(ESPERADO)


@pytest.mark.parametrize("nombre, accion", ESPERADO.items())
def test_cada_escenario_da_la_sugerencia_esperada(conexion, nombre, accion):
    assert sugerencia_de(conexion, nombre).accion == accion


def test_pull_up_vuelve_al_peso_anterior(conexion):
    assert sugerencia_de(conexion, "Pull-up").peso_kg == 5


def test_una_sesion_por_dia(conexion):
    (sesiones,) = conexion.execute("SELECT COUNT(*) FROM sesiones").fetchone()
    (fechas,) = conexion.execute("SELECT COUNT(DISTINCT fecha) FROM sesiones").fetchone()
    assert sesiones == fechas
