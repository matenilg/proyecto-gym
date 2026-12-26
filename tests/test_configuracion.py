import pytest

import configuracion
import db
from configuracion import EJERCICIOS, cargar_configuracion
from unidades import a_kg, desde_kg, formatear_peso, kg_a_lb, lb_a_kg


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


def test_recargar_no_pisa_la_unidad_elegida_en_la_app(conexion):
    cargar_configuracion(conexion)
    banca = db.id_de_ejercicio(conexion, "Press de banca")
    db.cambiar_unidad(conexion, banca, "lb")  # p. ej. gym nuevo con discos en lb
    cargar_configuracion(conexion)
    (unidad,) = conexion.execute(
        "SELECT unidad_ingreso FROM ejercicios WHERE id = ?", (banca,)
    ).fetchone()
    assert unidad == "lb"


@pytest.mark.parametrize("kg, unidad, texto", [
    (60.0, "kg", "60 kg"),
    (62.5, "kg", "62,5 kg"),
    (lb_a_kg(15), "lb", "15 lb"),
    (lb_a_kg(27.5), "lb", "27,5 lb"),
])
def test_formatear_peso(kg, unidad, texto):
    assert formatear_peso(kg, unidad) == texto


def test_a_kg_y_desde_kg_ida_y_vuelta():
    assert desde_kg(a_kg(45, "lb"), "lb") == 45
    assert a_kg(60, "kg") == 60

# ---------- Candidatos (no se cargan) ----------

def test_hay_30_candidatos_con_nombres_unicos():
    from configuracion import EJERCICIOS_CANDIDATOS
    nombres = [e["nombre"] for e in EJERCICIOS + EJERCICIOS_CANDIDATOS]
    assert len(EJERCICIOS_CANDIDATOS) == 30
    assert len(nombres) == len(set(nombres))  # ningún nombre repetido


def test_los_candidatos_no_se_cargan(conexion):
    cargar_configuracion(conexion)
    assert db.id_de_ejercicio(conexion, "Sentadilla con barra") is None


def test_cada_candidato_es_valido_si_se_mueve(conexion, monkeypatch):
    # Simula mover TODOS a EJERCICIOS: la base los acepta (rango dentro del modo, unidad, tipo...).
    from configuracion import EJERCICIOS_CANDIDATOS
    monkeypatch.setattr(configuracion, "EJERCICIOS", EJERCICIOS + EJERCICIOS_CANDIDATOS)
    cargar_configuracion(conexion)
    assert contar(conexion, "ejercicios") == 38