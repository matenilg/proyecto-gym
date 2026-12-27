import datetime

import pytest

import db
from configuracion import cargar_configuracion
from importar_notas import RIR_POR_DEFECTO, importar, interpretar
from progresion import Serie
from unidades import lb_a_kg

HOY = datetime.date(2026, 12, 26)


@pytest.fixture
def conexion():
    con = db.conectar(":memory:")
    cargar_configuracion(con)
    yield con
    con.close()


@pytest.fixture
def ejercicios(conexion):
    return db.listar_ejercicios(conexion)


def leer(texto, ejercicios):
    return interpretar(texto, ejercicios, HOY)


# ---------- Leer el texto ----------

def test_formato_basico_sin_rir_asume_2(ejercicios):
    registros, errores = leer("22/12\nBanca 60x10, 60x9, 60x8", ejercicios)
    assert errores == []
    (r,) = registros
    assert r.fecha == "2026-12-22"
    assert r.nombre == "Press de banca"
    assert r.series == [Serie(60, 10, RIR_POR_DEFECTO), Serie(60, 9, 2), Serie(60, 8, 2)]
    assert r.rir_asumido


def test_con_rir_y_decimales_con_coma(ejercicios):
    registros, errores = leer("22/12\nBanca 62,5x8@1, 62.5 x 7 @0", ejercicios)
    assert errores == []
    assert registros[0].series == [Serie(62.5, 8, 1), Serie(62.5, 7, 0)]
    assert not registros[0].rir_asumido


def test_series_repetidas_con_x3(ejercicios):
    registros, _ = leer("22/12\nRemo 60x10x3", ejercicios)
    assert registros[0].series == [Serie(60, 10, 2)] * 3


def test_peso_en_la_unidad_del_ejercicio(ejercicios):
    # Pull over se ingresa en lb: 40 -> 40 lb, guardado en kg.
    registros, _ = leer("22/12\nPullover 40x12", ejercicios)
    assert registros[0].series[0].peso_kg == pytest.approx(lb_a_kg(40))


def test_unidad_explicita_manda(ejercicios):
    registros, _ = leer("22/12\nPullover 20kg x12", ejercicios)
    assert registros[0].series[0].peso_kg == 20


def test_nombres_sin_tildes_ni_mayusculas(ejercicios):
    texto = "22/12\nBULGARA 25x12\nextension de cuadriceps 100x11\nPull up 5x8\nElevaciones laterales 15x12"
    registros, errores = leer(texto, ejercicios)
    assert errores == []
    assert [r.nombre for r in registros] == [
        "Sentadilla búlgara", "Extensión de cuádriceps", "Pull-up", "Elevaciones laterales"]


def test_varias_fechas(ejercicios):
    registros, _ = leer("20/12\nBanca 60x10\n\n22/12\nBanca 60x11", ejercicios)
    assert [r.fecha for r in registros] == ["2026-12-20", "2026-12-22"]


def test_fecha_futura_es_del_anio_pasado(ejercicios):
    # Hoy es 26/12/2026: un "30/12" no puede ser de este año.
    registros, _ = leer("30/12\nBanca 60x10", ejercicios)
    assert registros[0].fecha == "2025-12-30"


def test_fecha_con_anio(ejercicios):
    registros, _ = leer("03/11/2026\nBanca 60x10", ejercicios)
    assert registros[0].fecha == "2026-11-03"


# ---------- Errores ----------

def test_nombre_ambiguo_es_error(ejercicios):
    _, errores = leer("22/12\nPull 60x10", ejercicios)
    (error,) = errores
    assert "varios" in error.mensaje


def test_nombres_cortos_que_calzan_con_varios(ejercicios):
    # Con 38 ejercicios, "laterales" y "extension" calzan con más de uno.
    _, errores = leer("22/12\nlaterales 15x12\nextension 100x11", ejercicios)
    assert len(errores) == 2
    assert all("varios" in e.mensaje for e in errores)


def test_nombre_exacto_gana_aunque_otro_lo_contenga(ejercicios):
    # "Elevaciones laterales" está dentro de "Elevaciones laterales con mancuernas",
    # pero como calza exacto con uno, no es ambiguo.
    registros, errores = leer("22/12\nElevaciones laterales 15x12", ejercicios)
    assert errores == []
    assert registros[0].nombre == "Elevaciones laterales"


def test_nombre_desconocido_es_error(ejercicios):
    _, errores = leer("22/12\nEjercicio inventado 30x10", ejercicios)
    assert "No reconozco" in errores[0].mensaje


def test_ejercicio_sin_fecha_es_error(ejercicios):
    _, errores = leer("Banca 60x10", ejercicios)
    assert "fecha" in errores[0].mensaje


def test_linea_sin_series_es_error(ejercicios):
    _, errores = leer("22/12\nBanca: me sentí cansado", ejercicios)
    assert errores[0].numero_linea == 2


# ---------- Guardar ----------

def test_importar_guarda_y_no_duplica(conexion, ejercicios):
    registros, _ = leer("22/12\nBanca 60x10, 60x9\nRemo 60x8", ejercicios)

    importados, omitidos = importar(conexion, registros)
    assert (importados, omitidos) == (2, 0)
    banca = db.id_de_ejercicio(conexion, "Press de banca")
    assert db.historial_de_ejercicio(conexion, banca) == [[Serie(60, 10, 2), Serie(60, 9, 2)]]

    # Pegar la misma nota otra vez no duplica.
    assert importar(conexion, registros) == (0, 2)
    assert len(db.historial_de_ejercicio(conexion, banca)[0]) == 2


# ---------- Fase 3: con la base grande cargada ----------

def test_nombre_corto_prefiere_tu_ejercicio_sobre_los_de_la_base():
    from importar_notas import buscar_ejercicio
    ejercicios = [
        {"id": 1, "nombre": "Press de banca", "de_base": 0},
        {"id": 2, "nombre": "Press de banca con barra agarre medio", "de_base": 1},
        {"id": 3, "nombre": "Press de banca agarre cerrado", "de_base": 1},
    ]
    assert buscar_ejercicio("banca", ejercicios) == (ejercicios[0], "")


def test_si_solo_calzan_los_de_la_base_pide_mas_nombre():
    from importar_notas import buscar_ejercicio
    ejercicios = [{"id": 2, "nombre": "Curl araña", "de_base": 1}, {"id": 3, "nombre": "Curl Zottman", "de_base": 1}]
    encontrado, mensaje = buscar_ejercicio("curl", ejercicios)
    assert encontrado is None and "varios" in mensaje
