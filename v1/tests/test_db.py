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

# ---------- Fase 2: migración ----------

ESQUEMA_ANTIGUO = """
CREATE TABLE modos (id INTEGER PRIMARY KEY, nombre TEXT NOT NULL UNIQUE, rep_min INTEGER NOT NULL,
    rep_max INTEGER NOT NULL, rir_min INTEGER NOT NULL, rir_max INTEGER NOT NULL,
    descanso_compuesto TEXT NOT NULL, descanso_aislado TEXT NOT NULL, fuente TEXT NOT NULL);
CREATE TABLE ejercicios (id INTEGER PRIMARY KEY, nombre TEXT NOT NULL UNIQUE,
    modo_id INTEGER NOT NULL REFERENCES modos(id), rep_min INTEGER NOT NULL, rep_max INTEGER NOT NULL,
    incremento_kg REAL NOT NULL, unidad_ingreso TEXT NOT NULL, mancuernas INTEGER NOT NULL,
    tipo TEXT NOT NULL);
CREATE TABLE sesiones (id INTEGER PRIMARY KEY, fecha TEXT NOT NULL);
CREATE TABLE series (id INTEGER PRIMARY KEY, sesion_id INTEGER NOT NULL REFERENCES sesiones(id),
    ejercicio_id INTEGER NOT NULL REFERENCES ejercicios(id), orden INTEGER NOT NULL,
    peso_kg REAL NOT NULL, repeticiones INTEGER NOT NULL, rir INTEGER NOT NULL);
INSERT INTO modos VALUES (1, 'hipertrofia', 6, 12, 1, 3, '2 a 3 min', '1 a 2 min', 'x');
INSERT INTO ejercicios VALUES (1, 'Press de banca', 1, 6, 10, 5.0, 'kg', 0, 'compuesto');
INSERT INTO sesiones VALUES (1, '2026-12-22');
INSERT INTO series VALUES (1, 1, 1, 1, 60, 10, 2);
"""


def test_migracion_agrega_grupo_sin_perder_datos():
    # Una base creada ANTES de la Fase 2 (sin la columna grupo), con una serie guardada.
    con = db.conectar(":memory:")
    con.executescript(ESQUEMA_ANTIGUO)

    db.crear_tablas(con)  # aquí corre la migración

    columnas = {fila[1] for fila in con.execute("PRAGMA table_info(ejercicios)")}
    assert "grupo" in columnas
    assert db.historial_de_ejercicio(con, 1) == [[Serie(60, 10, 2)]]  # el historial sigue ahí
    db.crear_tablas(con)  # correrla otra vez no falla
    con.close()


def test_grupo_invalido_lo_rechaza_la_base(conexion, modo_id):
    with pytest.raises(sqlite3.IntegrityError):
        db.guardar_ejercicio(conexion, "Curl", modo_id, 8, 12, 2.268, "lb", 2, "aislado", "brazos")

# ---------- Fase 2: peso corporal y columna suma_peso_corporal ----------

def test_peso_corporal_uno_por_dia_y_ordenado(conexion):
    db.guardar_peso_corporal(conexion, "2026-12-20", 64.0)
    db.guardar_peso_corporal(conexion, "2026-12-01", 63.8)
    db.guardar_peso_corporal(conexion, "2026-12-20", 64.2)  # mismo día: reemplaza
    assert db.historial_peso_corporal(conexion) == [("2026-12-01", 63.8), ("2026-12-20", 64.2)]
    db.borrar_peso_corporal(conexion, "2026-12-01")
    assert db.historial_peso_corporal(conexion) == [("2026-12-20", 64.2)]


def test_peso_corporal_invalido_lo_rechaza_la_base(conexion):
    with pytest.raises(sqlite3.IntegrityError):
        db.guardar_peso_corporal(conexion, "2026-12-20", 0)


def test_migracion_agrega_suma_peso_corporal_y_tabla_peso_corporal():
    con = db.conectar(":memory:")
    con.executescript(ESQUEMA_ANTIGUO)
    db.crear_tablas(con)
    columnas = {fila[1] for fila in con.execute("PRAGMA table_info(ejercicios)")}
    assert {"grupo", "suma_peso_corporal"} <= columnas
    assert db.listar_ejercicios(con)[0]["suma_peso_corporal"] == 0  # valor por defecto
    assert db.historial_peso_corporal(con) == []                      # tabla nueva creada
    con.close()

def test_migracion_agrega_columna_video():
    con = db.conectar(":memory:")
    con.executescript(ESQUEMA_ANTIGUO)
    db.crear_tablas(con)
    assert db.listar_ejercicios(con)[0]["video"] is None
    con.close()

# ---------- Fase 2: hora de las series y migración general ----------

def test_horas_de_fecha_de_todos_los_ejercicios(conexion, banca_id):
    sesion = db.sesion_de_fecha(conexion, "2026-12-26")
    db.registrar_serie(conexion, sesion, banca_id, 60, 10, 2, hora="18:40")
    db.registrar_serie(conexion, sesion, banca_id, 60, 9, 2, hora="18:05")
    db.registrar_serie(conexion, sesion, banca_id, 60, 8, 2)  # importada: sin hora
    assert db.horas_de_fecha(conexion, "2026-12-26") == ["18:05", "18:40"]


def test_migracion_agrega_hora_a_series_y_provisional_a_ejercicios():
    con = db.conectar(":memory:")
    con.executescript(ESQUEMA_ANTIGUO)
    db.crear_tablas(con)
    assert "hora" in {fila[1] for fila in con.execute("PRAGMA table_info(series)")}
    assert db.listar_ejercicios(con)[0]["provisional"] == 0
    con.close()

# ---------- Ajustes: salto propio y preferencias ----------

def test_salto_propio_tiene_prioridad(conexion, banca_id):
    db.cambiar_incremento(conexion, banca_id, 2.5)
    assert db.config_de_ejercicio(conexion, banca_id).incremento_kg == 2.5
    banca = next(e for e in db.listar_ejercicios(conexion) if e["id"] == banca_id)
    assert (banca["incremento_kg"], banca["incremento_propio"], banca["incremento_config"]) == (2.5, 2.5, 5.0)
    db.cambiar_incremento(conexion, banca_id, None)  # volver al de configuracion.py
    assert db.config_de_ejercicio(conexion, banca_id).incremento_kg == 5.0


def test_salto_propio_invalido(conexion, banca_id):
    with pytest.raises(sqlite3.IntegrityError):
        db.cambiar_incremento(conexion, banca_id, 0)


def test_ajustes_se_guardan(conexion):
    assert db.leer_ajuste(conexion, "vista_unidad", "Según el ejercicio") == "Según el ejercicio"
    db.guardar_ajuste(conexion, "vista_unidad", "lb")
    db.guardar_ajuste(conexion, "vista_unidad", "kg")
    assert db.leer_ajuste(conexion, "vista_unidad", "x") == "kg"

# ---------- Fase 3: modo por ejercicio y descanso en segundos ----------

def test_migracion_agrega_modo_propio_y_descanso_en_segundos():
    con = db.conectar(":memory:")
    con.executescript(ESQUEMA_ANTIGUO)
    db.crear_tablas(con)
    fila = db.listar_ejercicios(con)[0]
    assert fila["modo_propio_id"] is None and fila["modo"]  # sigue en su modo de siempre
    assert db.parametros_del_modo(con, fila["id"])["descanso_seg"] is None  # hasta que se recargue el modo
    con.close()


def test_renombrar_conserva_el_ejercicio_y_no_junta_dos():
    from nuevo_ejercicio import armar_ejercicio
    con = db.conectar(":memory:")
    db.crear_tablas(con)
    from configuracion import MODO_HIPERTROFIA
    db.guardar_modo(con, **MODO_HIPERTROFIA)
    modo = db.id_del_modo(con, "hipertrofia")
    viejo = db.guardar_ejercicio(con, modo_id=modo, **armar_ejercicio("Pájaros en máquina", "pull", "aislado",
                                                                     "Polea o máquina", 2, 10, 12))
    otro = db.guardar_ejercicio(con, modo_id=modo, **armar_ejercicio("Curl", "pull", "aislado",
                                                                    "Polea o máquina", 2, 10, 12))
    db.renombrar_ejercicios(con, {"Pájaros en máquina": "Reverse fly en máquina", "Curl": "Reverse fly en máquina"})
    assert db.id_de_ejercicio(con, "Reverse fly en máquina") == viejo  # mismo id: conserva series y ajustes
    assert db.id_de_ejercicio(con, "Curl") == otro  # el nombre nuevo ya existía: no se toca
    db.renombrar_ejercicios(con, {"Pájaros en máquina": "Reverse fly en máquina"})  # volver a correrlo no hace nada
    assert len(db.listar_ejercicios(con)) == 2
