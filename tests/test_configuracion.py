import pytest

import configuracion
import db
from configuracion import EJERCICIOS, cargar_configuracion
from unidades import kg_a_lb, lb_a_kg


@pytest.fixture
def conexion():
    con = db.conectar(":memory:")
    yield con
    con.close()


def contar(conexion, tabla):
    return conexion.execute(f"SELECT COUNT(*) FROM {tabla}").fetchone()[0]


def test_carga_el_modo_y_los_8_ejercicios(conexion):
    cargar_configuracion(conexion)
    assert contar(conexion, "modos") == 1
    assert contar(conexion, "ejercicios") == 8


def test_cargar_dos_veces_no_duplica(conexion):
    cargar_configuracion(conexion)
    cargar_configuracion(conexion)
    assert contar(conexion, "ejercicios") == 8


def test_recargar_actualiza_un_cambio(conexion, monkeypatch):
    cargar_configuracion(conexion)
    id_antes = db.id_de_ejercicio(conexion, "Press de banca")

    # Simula cambiarse de gym: la banca ahora sube de 2,5 kg.
    banca_nueva = {**EJERCICIOS[0], "incremento_kg": 2.5}
    monkeypatch.setattr(configuracion, "EJERCICIOS", [banca_nueva] + EJERCICIOS[1:])
    cargar_configuracion(conexion)

    assert db.id_de_ejercicio(conexion, "Press de banca") == id_antes  # mismo id: el historial se conserva
    assert db.config_de_ejercicio(conexion, id_antes).incremento_kg == 2.5


def test_10_lb_en_kg():
    assert lb_a_kg(10) == pytest.approx(4.536, abs=0.001)


def test_ida_y_vuelta_lb_kg():
    assert kg_a_lb(lb_a_kg(25)) == pytest.approx(25)
