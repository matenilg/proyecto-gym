import pytest

import configuracion
import db
from configuracion import EJERCICIOS, VIDEOS, cargar_configuracion, filtrar_ejercicios
from unidades import a_kg, desde_kg, formatear_peso, kg_a_lb, lb_a_kg


@pytest.fixture
def conexion():
    con = db.conectar(":memory:")
    yield con
    con.close()


def contar(conexion, tabla):
    return conexion.execute(f"SELECT COUNT(*) FROM {tabla}").fetchone()[0]


def test_carga_el_modo_y_los_38_ejercicios(conexion):
    cargar_configuracion(conexion)
    assert contar(conexion, "modos") == 1
    assert contar(conexion, "ejercicios") == 38


def test_cargar_dos_veces_no_duplica(conexion):
    cargar_configuracion(conexion)
    cargar_configuracion(conexion)
    assert contar(conexion, "ejercicios") == 38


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

# ---------- Lista completa ----------

def test_nombres_unicos():
    nombres = [e["nombre"] for e in EJERCICIOS]
    assert len(nombres) == len(set(nombres))


def test_los_8_iniciales_mantienen_su_id(conexion):
    # Las bases ya creadas tienen estos ids: cambiar el orden los desordenaría.
    cargar_configuracion(conexion)
    iniciales = ["Press de banca", "Pull over", "Remo", "Pull-up", "Elevaciones laterales",
                 "Curl bayesiano", "Sentadilla búlgara", "Extensión de cuádriceps"]
    assert [db.id_de_ejercicio(conexion, n) for n in iniciales] == list(range(1, 9))

# ---------- Fase 2: grupos y filtro por día ----------

def test_todos_los_ejercicios_tienen_grupo_valido():
    assert all(e.get("grupo") in {"push", "pull", "legs", "core"} for e in EJERCICIOS)


def test_el_grupo_llega_a_la_base(conexion):
    cargar_configuracion(conexion)
    banca = next(e for e in db.listar_ejercicios(conexion) if e["nombre"] == "Press de banca")
    assert banca["grupo"] == "push"


def _ej(nombre, grupo):
    return {"nombre": nombre, "grupo": grupo}


LISTA = [_ej("Sentadilla", "legs"), _ej("Remo", "pull"), _ej("Crunch", "core"),
         _ej("Banca", "push"), _ej("Aperturas", "push")]


def test_filtro_upper():
    nombres = [e["nombre"] for e in filtrar_ejercicios(LISTA, "Upper")]
    assert nombres == ["Aperturas", "Banca", "Remo", "Crunch"]  # push, pull, core; alfabético


def test_filtro_lower():
    assert [e["nombre"] for e in filtrar_ejercicios(LISTA, "Lower")] == ["Sentadilla", "Crunch"]


@pytest.mark.parametrize("dia", ["Auxiliares", "Todos"])
def test_auxiliares_y_todos_muestran_todo(dia):
    assert len(filtrar_ejercicios(LISTA, dia)) == 5


def test_orden_ignora_tildes():
    lista = [_ej("Zancadas", "legs"), _ej("Aducción", "legs"), _ej("Abducción", "legs")]
    assert [e["nombre"] for e in filtrar_ejercicios(lista, "Lower")] == ["Abducción", "Aducción", "Zancadas"]


def test_ejercicio_sin_grupo_solo_en_todos():
    lista = LISTA + [_ej("Raro", None)]
    assert "Raro" not in [e["nombre"] for e in filtrar_ejercicios(lista, "Upper")]
    assert filtrar_ejercicios(lista, "Todos")[-1]["nombre"] == "Raro"  # al final

def test_pull_up_y_fondos_suman_peso_corporal(conexion):
    cargar_configuracion(conexion)
    con_pc = {e["nombre"] for e in db.listar_ejercicios(conexion) if e["suma_peso_corporal"]}
    assert con_pc == {"Pull-up", "Fondos en paralelas"}

# ---------- Fase 2: videos de técnica ----------

def test_cada_ejercicio_tiene_video_de_youtube():
    nombres = {e["nombre"] for e in EJERCICIOS}
    assert set(VIDEOS) == nombres  # ni faltan ni hay nombres mal escritos
    for link in VIDEOS.values():
        assert link.startswith("https://www.youtube.com/watch?v=")


def test_el_video_llega_a_la_base(conexion):
    cargar_configuracion(conexion)
    banca = next(e for e in db.listar_ejercicios(conexion) if e["nombre"] == "Press de banca")
    assert banca["video"] == VIDEOS["Press de banca"]

def test_salto_ajustado_en_la_app_no_lo_pisa_configuracion(conexion):
    cargar_configuracion(conexion)
    banca = db.id_de_ejercicio(conexion, "Press de banca")
    db.cambiar_incremento(conexion, banca, 2.5)
    cargar_configuracion(conexion)  # se ejecuta cada vez que se abre la app
    assert db.config_de_ejercicio(conexion, banca).incremento_kg == 2.5