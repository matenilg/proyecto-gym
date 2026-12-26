import sqlite3

import pytest

import db
from progresion import ConfigEjercicio, Serie, sugerir_proxima_sesion


@pytest.fixture
def conexion():
    """Base de datos nueva en memoria para cada prueba: nunca toca datos reales."""
    con = db.conectar(":memory:")
    db.crear_tablas(con)
    yield con
    con.close()


@pytest.fixture
def modo_id(conexion):
    return db.guardar_modo(conexion, "hipertrofia", 6, 12, 1, 3,
                           "2 a 3 min", "1 a 2 min", "Pendiente de verificar")


@pytest.fixture
def banca_id(conexion, modo_id):
    return db.guardar_ejercicio(conexion, "Press banca", modo_id, 8, 12, 5.0,
                                "kg", 0, "compuesto")


def test_crear_tablas_dos_veces_no_falla(conexion):
    db.crear_tablas(conexion)


def test_rango_fuera_del_modo_da_error(conexion, modo_id):
    with pytest.raises(ValueError):
        db.guardar_ejercicio(conexion, "Curl", modo_id, 10, 15, 2.268, "lb", 2, "aislado")


def test_unidad_invalida_la_rechaza_la_base(conexion, modo_id):
    with pytest.raises(sqlite3.IntegrityError):
        db.guardar_ejercicio(conexion, "Curl", modo_id, 8, 12, 2.268, "libras", 2, "aislado")


def test_serie_de_sesion_inexistente_da_error(conexion, banca_id):
    with pytest.raises(sqlite3.IntegrityError):
        db.registrar_serie(conexion, 999, banca_id, 60, 10, 2)


def test_orden_de_series_se_calcula_solo(conexion, banca_id):
    sesion = db.crear_sesion(conexion, "2026-12-26")
    for _ in range(3):
        db.registrar_serie(conexion, sesion, banca_id, 60, 10, 2)
    ordenes = [fila[0] for fila in conexion.execute("SELECT orden FROM series ORDER BY id")]
    assert ordenes == [1, 2, 3]


def test_historial_vacio(conexion, banca_id):
    assert db.historial_de_ejercicio(conexion, banca_id) == []


def test_historial_agrupa_por_sesion_y_ordena_por_fecha(conexion, banca_id):
    # Se registra primero la sesión más nueva, para comprobar que ordena por fecha.
    nueva = db.crear_sesion(conexion, "2026-12-29")
    db.registrar_serie(conexion, nueva, banca_id, 62.5, 8, 2)
    vieja = db.crear_sesion(conexion, "2026-12-26")
    db.registrar_serie(conexion, vieja, banca_id, 60, 12, 2)
    db.registrar_serie(conexion, vieja, banca_id, 60, 11, 1)

    historial = db.historial_de_ejercicio(conexion, banca_id)
    assert historial == [
        [Serie(60, 12, 2), Serie(60, 11, 1)],
        [Serie(62.5, 8, 2)],
    ]


def test_historial_solo_trae_el_ejercicio_pedido(conexion, modo_id, banca_id):
    curl = db.guardar_ejercicio(conexion, "Curl", modo_id, 8, 12, 2.268, "lb", 2, "aislado")
    sesion = db.crear_sesion(conexion, "2026-12-26")
    db.registrar_serie(conexion, sesion, banca_id, 60, 10, 2)
    db.registrar_serie(conexion, sesion, curl, 11.34, 12, 2)

    assert db.historial_de_ejercicio(conexion, curl) == [[Serie(11.34, 12, 2)]]


def test_config_de_ejercicio(conexion, banca_id):
    assert db.config_de_ejercicio(conexion, banca_id) == ConfigEjercicio(8, 12, 5.0, 1)


def test_de_la_base_a_la_sugerencia(conexion, banca_id):
    # Prueba de integración: base de datos -> regla de progresión.
    sesion = db.crear_sesion(conexion, "2026-12-26")
    for _ in range(3):
        db.registrar_serie(conexion, sesion, banca_id, 60, 12, 2)

    historial = db.historial_de_ejercicio(conexion, banca_id)
    config = db.config_de_ejercicio(conexion, banca_id)
    sugerencia = sugerir_proxima_sesion(historial, config)
    assert sugerencia.accion == "subir"
    assert sugerencia.peso_kg == 65


# ---------- Paso 4: funciones para la pantalla ----------

def test_sesion_de_fecha_crea_una_sola_vez(conexion):
    primera = db.sesion_de_fecha(conexion, "2026-12-26")
    segunda = db.sesion_de_fecha(conexion, "2026-12-26")
    assert primera == segunda
    assert db.buscar_sesion(conexion, "2026-12-27") is None


def test_series_de_sesion_y_borrar_la_ultima(conexion, banca_id):
    sesion = db.sesion_de_fecha(conexion, "2026-12-26")
    db.registrar_serie(conexion, sesion, banca_id, 60, 10, 2)
    db.registrar_serie(conexion, sesion, banca_id, 60, 9, 1)

    series = db.series_de_sesion(conexion, sesion, banca_id)
    assert [s for _, s in series] == [Serie(60, 10, 2), Serie(60, 9, 1)]

    ultima_id, _ = series[-1]
    db.borrar_serie(conexion, ultima_id)
    assert [s for _, s in db.series_de_sesion(conexion, sesion, banca_id)] == [Serie(60, 10, 2)]


def test_ultima_serie(conexion, banca_id):
    assert db.ultima_serie(conexion, banca_id) is None
    sesion = db.sesion_de_fecha(conexion, "2026-12-26")
    db.registrar_serie(conexion, sesion, banca_id, 60, 10, 2)
    db.registrar_serie(conexion, sesion, banca_id, 60, 8, 1)
    assert db.ultima_serie(conexion, banca_id) == Serie(60, 8, 1)


def test_listar_ejercicios(conexion, banca_id):
    (ejercicio,) = db.listar_ejercicios(conexion)
    assert ejercicio["nombre"] == "Press banca"
    assert ejercicio["unidad_ingreso"] == "kg"

# ---------- Paso 5 y 6: sugerencia, última vez y progreso ----------

def _dos_sesiones(conexion, banca_id):
    vieja = db.crear_sesion(conexion, "2026-12-22")
    db.registrar_serie(conexion, vieja, banca_id, 60, 12, 2)
    db.registrar_serie(conexion, vieja, banca_id, 60, 11, 2)
    hoy = db.crear_sesion(conexion, "2026-12-26")
    db.registrar_serie(conexion, hoy, banca_id, 65, 8, 2)


def test_historial_antes_de_una_fecha_excluye_esa_fecha(conexion, banca_id):
    _dos_sesiones(conexion, banca_id)
    assert db.historial_de_ejercicio(conexion, banca_id, antes_de="2026-12-26") == [
        [Serie(60, 12, 2), Serie(60, 11, 2)]
    ]
    assert len(db.historial_de_ejercicio(conexion, banca_id)) == 2


def test_ultima_sesion_con_fecha(conexion, banca_id):
    assert db.ultima_sesion(conexion, banca_id) is None
    _dos_sesiones(conexion, banca_id)
    assert db.ultima_sesion(conexion, banca_id) == ("2026-12-26", [Serie(65, 8, 2)])
    fecha, _ = db.ultima_sesion(conexion, banca_id, antes_de="2026-12-26")
    assert fecha == "2026-12-22"


def test_progreso_una_fila_por_sesion(conexion, banca_id):
    _dos_sesiones(conexion, banca_id)
    assert db.progreso_de_ejercicio(conexion, banca_id) == [
        {"fecha": "2026-12-22", "peso_kg": 60, "reps_total": 23, "reps_max": 12},
        {"fecha": "2026-12-26", "peso_kg": 65, "reps_total": 8, "reps_max": 8},
    ]


def test_config_trae_la_unidad(conexion, modo_id):
    curl = db.guardar_ejercicio(conexion, "Curl", modo_id, 8, 12, 2.268, "lb", 2, "aislado")
    assert db.config_de_ejercicio(conexion, curl).unidad == "lb"


def test_parametros_del_modo_segun_tipo(conexion, modo_id, banca_id):
    curl = db.guardar_ejercicio(conexion, "Curl", modo_id, 8, 12, 2.268, "lb", 2, "aislado")
    assert db.parametros_del_modo(conexion, banca_id)["descanso"] == "2 a 3 min"
    assert db.parametros_del_modo(conexion, curl)["descanso"] == "1 a 2 min"
    assert db.parametros_del_modo(conexion, curl)["fuente"] == "Pendiente de verificar"

def test_carpeta_de_datos():
    assert db.carpeta_de_datos("emscripten") == "/mnt"  # teléfono (stlite)
    assert db.carpeta_de_datos("win32") == "."           # PC

def test_rutas_de_bases_en_pc_y_telefono():
    assert db.rutas_de_bases("win32") == {"Real": "./gym.db", "Ejemplo": "./ejemplo.db"}
    assert db.rutas_de_bases("emscripten") == {"Real": "/mnt/gym.db"}  # sin "Ejemplo"