import pytest

import db
from base_ejercicios import RANGO_SUGERIDO, cargar_base, como_ejercicio, disponibles, video_de
from base_ejercicios_datos import BASE
from configuracion import EJERCICIOS
from nuevo_ejercicio import EQUIPOS, GRUPOS, armar_ejercicio, clave, normalizar_video, validar


def test_la_base_es_grande_y_sin_nombres_repetidos():
    assert len(BASE) >= 400
    assert len({clave(e["nombre"]) for e in BASE}) == len(BASE)


def test_cada_ejercicio_de_la_base_se_puede_agregar():
    # Todo ejercicio de la base pasa por el mismo camino que uno escrito a mano.
    malos = []
    for ejercicio in BASE:
        rep_min, rep_max = RANGO_SUGERIDO[ejercicio["tipo"]]
        nuevo = armar_ejercicio(ejercicio["nombre"], ejercicio["grupo"], ejercicio["tipo"], ejercicio["equipo"],
                                ejercicio["mancuernas"] or 2, rep_min, rep_max)
        if ejercicio["equipo"] not in EQUIPOS or validar(nuevo, [], (6, 12)):
            malos.append(ejercicio["nombre_en"])
    assert malos == []


def test_no_ofrece_los_que_ya_tienes():
    base = [{"nombre": "Face pull"}, {"nombre": "Remo sentado en polea"}]
    assert disponibles(["FACE PULL"], base) == [{"nombre": "Remo sentado en polea"}]


def test_ninguno_choca_con_tus_38_salvo_los_que_filtra_disponibles():
    tuyos = [e["nombre"] for e in EJERCICIOS]
    assert all(clave(e["nombre"]) not in {clave(n) for n in tuyos} for e in disponibles(tuyos))


def test_video_es_una_busqueda_de_youtube_valida():
    link = video_de("Curl martillo")
    assert link == "https://www.youtube.com/results?search_query=Curl+martillo+t%C3%A9cnica"
    assert normalizar_video(link) == link  # el formulario lo acepta


# ---------- Carga directa en la app ----------

@pytest.fixture
def conexion():
    from configuracion import cargar_configuracion
    con = db.conectar(":memory:")
    cargar_configuracion(con)  # tus 38 + la base
    yield con
    con.close()


def test_la_app_carga_toda_la_base_junto_a_tus_38(conexion):
    nombres = [e["nombre"] for e in db.listar_ejercicios(conexion)]
    assert len(nombres) == 38 + len(disponibles([e["nombre"] for e in EJERCICIOS]))
    assert len({clave(n) for n in nombres}) == len(nombres)  # sin repetidos


def test_los_de_la_base_tienen_las_mismas_categorias_que_los_tuyos(conexion):
    for e in db.listar_ejercicios(conexion):
        assert e["grupo"] in GRUPOS and e["tipo"] in RANGO_SUGERIDO
        assert e["unidad_ingreso"] in ("kg", "lb") and e["mancuernas"] in (0, 1, 2)
        assert e["video"] is None or e["video"].startswith("https://www.youtube.com/")
        assert e["provisional"] == 0  # no hay que «aceptarlos»: vienen de una base revisada


def test_volver_a_cargar_no_hace_nada_si_la_base_no_cambio(conexion):
    modo_id = db.id_del_modo(conexion, "hipertrofia")
    assert cargar_base(conexion, modo_id) == 0


def test_una_base_nueva_agrega_solo_lo_que_falta_sin_pisar_tus_ajustes(conexion):
    modo_id = db.id_del_modo(conexion, "hipertrofia")
    curl = db.id_de_ejercicio(conexion, "Curl martillo")
    db.cambiar_unidad(conexion, curl, "kg")  # ajuste tuyo en la app
    extra = {"nombre": "Ejercicio inventado", "nombre_en": "x", "musculo": "pecho", "grupo": "push",
             "tipo": "aislado", "equipo": "Polea o máquina", "mancuernas": 0}
    agregados = cargar_base(conexion, modo_id, base=BASE + [extra], version="otra")
    assert agregados == 1
    fila = next(e for e in db.listar_ejercicios(conexion) if e["id"] == curl)
    assert fila["unidad_ingreso"] == "kg"


def test_como_ejercicio_usa_el_equipo_para_salto_y_unidad():
    polea = next(e for e in BASE if e["equipo"] == "Polea o máquina")
    assert como_ejercicio(polea)["unidad_ingreso"] == "lb"



def test_las_equivalencias_apuntan_a_tus_ejercicios_y_no_estan_en_la_base():
    from herramientas.generar_base_ejercicios import EQUIVALE_A_TUYO
    assert set(EQUIVALE_A_TUYO.values()) <= {e["nombre"] for e in EJERCICIOS}
    assert not {e["nombre_en"] for e in BASE} & set(EQUIVALE_A_TUYO)
