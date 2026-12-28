import datetime
import json
"""Pruebas de la pantalla con AppTest (viene con Streamlit): corre app.py sin navegador."""

from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest
from streamlit.testing.v1 import AppTest

import db
from base_ejercicios import disponibles
from configuracion import EJERCICIOS
from nuevo_ejercicio import clave

APP = str(Path(__file__).parent.parent / "app.py")


@pytest.fixture
def app(tmp_path, monkeypatch):
    # Corre en una carpeta temporal: crea su propio gym.db, nunca toca el real.
    monkeypatch.chdir(tmp_path)
    at = AppTest.from_file(APP, default_timeout=30)
    at.run()
    assert not at.exception
    return at


def series_guardadas():
    con = db.conectar("gym.db")
    filas = con.execute("SELECT peso_kg, repeticiones, rir FROM series ORDER BY id").fetchall()
    con.close()
    return filas


TOTAL = 38 + len(disponibles([e["nombre"] for e in EJERCICIOS]))  # tus 38 + la base grande


def _componente_selector(app):
    return next(e.proto for e in app.main
                if type(e).__name__ == "UnknownElement" and e.proto.component_name == "fornnido_selector")


def selector(app):
    """Lo que recibe el selector propio (selector.py): {"opciones": [{"id", "nombre"}], "elegido": id}."""
    datos = json.loads(_componente_selector(app).json)
    return datos.get("data", datos)


def elegir(app, ejercicio_id):
    """Como tocar un ejercicio en el selector (en el navegador lo hace el JavaScript del componente)."""
    # La clave es «<base>_ejercicio» (Real o Ejemplo): sale del id del componente, «...-<clave>_componente».
    clave = _componente_selector(app).id.rsplit("-", 1)[1].removesuffix("_componente")
    app.session_state[clave] = ejercicio_id
    return app.run()


def test_la_pantalla_carga_tus_38_y_la_base_en_orden_alfabetico(app):
    opciones = nombres_en_selector(app)
    assert len(opciones) == TOTAL
    assert opciones == sorted(opciones, key=lambda n: clave(n.removeprefix("🆕 ")))


def test_guardar_y_borrar_una_serie(app):
    elegir(app, 1)  # Press de banca (ya no es el primero de la lista)
    app.number_input[0].set_value(60.0)   # peso
    app.number_input[1].set_value(10)     # repeticiones
    app.button[0].click().run()           # Guardar serie
    assert not app.exception
    assert series_guardadas() == [(60.0, 10, 2)]

    app.button[1].click().run()           # Borrar última serie
    assert not app.exception
    assert series_guardadas() == []


def test_un_ejercicio_en_lb_se_guarda_en_kg(app):
    elegir(app, 2)   # Pull over (polea, en lb)
    app.number_input[0].set_value(40.0)
    app.button[0].click().run()
    assert not app.exception
    (peso_kg, _, _), = series_guardadas()
    assert peso_kg == pytest.approx(18.14, abs=0.01)  # 40 lb


def test_sugerencia_en_pantalla_con_datos_de_ejemplo(app):
    app.sidebar.radio[0].set_value("Ejemplo").run()
    elegir(app, 1)  # Press de banca (ya no es el primero de la lista)
    assert not app.exception
    # Press de banca (id 1): el escenario termina en 10/10/10 con RIR 2 -> subir a 65 kg.
    assert "Subir: 65 kg" in app.success[0].value
    assert "Última vez" in app.markdown[0].value


def test_sugerencia_en_libras(app):
    app.sidebar.radio[0].set_value("Ejemplo").run()
    elegir(app, 5)  # Elevaciones laterales (polea, lb): tope al fallo
    assert not app.exception
    assert "Mantener: 15 lb" in app.info[0].value
    assert "kg" not in app.info[0].value


def test_el_peso_se_prellena_con_la_sugerencia(app):
    app.sidebar.radio[0].set_value("Ejemplo").run()
    elegir(app, 1)  # Press de banca (ya no es el primero de la lista)
    assert app.number_input[0].value == 65  # banca: sugerencia subir a 65 kg

def test_grafico_de_progreso_y_tabla(app):
    app.sidebar.radio[0].set_value("Ejemplo").run()
    elegir(app, 1)  # Press de banca (ya no es el primero de la lista)
    app.toggle[0].set_value(True).run()  # "Ver como tabla"
    assert not app.exception
    tabla = app.dataframe[0].value
    assert len(tabla) == 5  # banca tiene 5 sesiones de ejemplo
    assert list(tabla.columns) == ["Peso (kg)", "Repeticiones totales", "1RM estimado (kg)"]
    assert list(tabla["Peso (kg)"]) == [60, 60, 60, 60, 60]


def test_grafico_con_una_sola_sesion_avisa(app):
    app.sidebar.radio[0].set_value("Ejemplo").run()
    elegir(app, 8)  # Extensión de cuádriceps: 1 sesión
    assert not app.exception
    assert any("al menos 2 sesiones" in m.value for m in app.markdown)

def test_boton_de_respaldo_en_la_barra_lateral(app):
    assert not app.exception
    assert len(app.get("download_button")) == 1  # la lógica del respaldo se prueba en test_respaldo.py

def test_al_subir_de_peso_las_reps_parten_del_minimo(app):
    app.sidebar.radio[0].set_value("Ejemplo").run()
    elegir(app, 1)  # Press de banca (ya no es el primero de la lista)
    # Banca: la sugerencia es subir a 65 kg; el rango es 6-10 -> se prellena con 6.
    assert app.number_input[1].value == 6


def test_si_mantiene_las_reps_son_las_de_la_primera_serie_anterior(app):
    app.sidebar.radio[0].set_value("Ejemplo").run()
    elegir(app, 2)  # Pull over: mantener; vez anterior 12/11/10 -> 12 (la más fresca)
    assert app.number_input[1].value == 12

def test_importar_desde_notas_en_pantalla(app):
    app.text_area[0].set_value("22/12\nBanca 60x10, 60x9\nEjercicio inventado 30x10").run()
    assert not app.exception
    assert len(app.error) == 1  # no existe: no deja importar. «Banca» = tu Press de banca, no los de la base
    app.text_area[0].set_value("22/12\nBanca 60x10, 60x9").run()
    assert len(app.error) == 0
    boton = next(b for b in app.button if b.label.startswith("Importar"))
    boton.click().run()
    assert not app.exception
    assert series_guardadas() == [(60.0, 10, 2), (60.0, 9, 2)]

# ---------- Fase 2: filtro por tipo de día ----------

def nombres_en_selector(app):
    return [o["nombre"] for o in selector(app)["opciones"]]


def test_filtro_por_dia_por_defecto_todos(app):
    assert app.get("button_group")[0].value == "Todos"
    assert len(nombres_en_selector(app)) == TOTAL


def test_filtro_upper_y_lower(app):
    app.get("button_group")[0].set_value("Upper").run()
    assert not app.exception
    upper = nombres_en_selector(app)
    assert "Press de banca" in upper and "Remo" in upper and "Crunch en polea" in upper
    assert "Sentadilla búlgara" not in upper

    app.get("button_group")[0].set_value("Lower").run()
    lower = nombres_en_selector(app)
    assert "Sentadilla búlgara" in lower and "Crunch en polea" in lower
    assert "Press de banca" not in lower

def test_el_selector_recibe_los_nombres_con_tildes_y_el_elegido(app):
    # El filtro sin tildes corre en el navegador (JavaScript de selector.py), probado con Playwright.
    datos = selector(app)
    assert "Curl nórdico" in nombres_en_selector(app)
    assert datos["elegido"] in [o["id"] for o in datos["opciones"]]
    assert not app.text_input or all(t.label != "🔎 Buscar ejercicio" for t in app.text_input)  # un solo control


# ---------- Fase 2: peso corporal y 1RM ----------

def test_guardar_peso_corporal_desde_la_pantalla(app):
    campo = next(n for n in app.number_input if n.label == "Peso corporal (kg)")
    campo.set_value(64.3).run()
    boton = next(b for b in app.button if b.label.startswith("Guardar peso"))
    boton.click().run()
    assert not app.exception
    con = db.conectar("gym.db")
    assert [p for _, p in db.historial_peso_corporal(con)] == [64.3]
    con.close()


def test_1rm_de_pull_up_con_datos_de_ejemplo(app):
    app.sidebar.radio[0].set_value("Ejemplo").run()
    elegir(app, 4)  # Pull-up (suma peso corporal)
    app.toggle[0].set_value(True).run()
    assert not app.exception
    tabla = app.dataframe[0].value
    # Primera sesión: 63,8 kg + 5 kg de lastre, 8 reps + RIR 2 -> 68,8 x (1 + 10/30)
    assert tabla["1RM estimado (kg)"].iloc[0] == pytest.approx(91.73, abs=0.01)

def test_peso_corporal_es_independiente_de_la_fecha_de_la_sesion(app):
    import datetime
    sesion = next(d for d in app.date_input if d.label == "Fecha")
    sesion.set_value(datetime.date(2026, 12, 20)).run()       # sesión de otro día
    assert any(n.label == "Peso corporal (kg)" for n in app.sidebar.number_input)  # está en la barra lateral
    next(n for n in app.number_input if n.label == "Peso corporal (kg)").set_value(64.0).run()
    next(b for b in app.button if b.label.startswith("Guardar peso")).click().run()
    con = db.conectar("gym.db")
    assert db.historial_peso_corporal(con) == [(datetime.date.today().isoformat(), 64.0)]  # fecha del pesaje
    con.close()

def test_boton_de_video_de_tecnica(app):
    elegir(app, 1)  # Press de banca
    assert not app.exception
    botones = [b for b in app.get("link_button") if b.proto.label == "▶️ Ver técnica"]
    assert len(botones) == 1
    assert botones[0].proto.url.startswith("https://www.youtube.com/watch?v=")

# ---------- Fase 2: agregar ejercicio y hora de la sesión ----------

def _expander_agregar(app):  # «Agregar a mano» está dentro de ⚙️ Opciones (barra lateral)
    return next(e for e in app.sidebar.expander if e.label == "⚙️ Opciones")


def test_agregar_ejercicio_provisional_y_proponerlo(app):
    caja = _expander_agregar(app)
    next(t for t in caja.text_input if t.label == "Nombre").input("Remo Meadows")
    next(t for t in caja.text_input if t.label.startswith("Video")).input("https://youtu.be/pLWGR3sMz2c?si=x")
    next(b for b in caja.button if b.label == "Agregar").click().run()
    assert not app.exception
    con = db.conectar("gym.db")
    nuevo = next(e for e in db.listar_ejercicios(con) if e["nombre"] == "Remo Meadows")
    con.close()
    assert nuevo["provisional"] == 1
    assert nuevo["video"] == "https://www.youtube.com/watch?v=pLWGR3sMz2c"
    assert nuevo["unidad_ingreso"] == "kg" and nuevo["mancuernas"] == 0  # equipo por defecto: barra
    propuestas = [b for b in app.get("link_button") if b.proto.label == "📨 Proponer"]
    assert len(propuestas) == 1
    assert propuestas[0].proto.url.startswith("https://github.com/matenilg/proyecto-gym/issues/new?")
    assert any(o.startswith("🆕 Remo Meadows") for o in nombres_en_selector(app))


def test_proponer_en_modo_fuerza_usa_el_rango_original(app):
    caja = _expander_agregar(app)
    next(t for t in caja.text_input if t.label == "Nombre").input("Remo Meadows")
    next(b for b in caja.button if b.label == "Agregar").click().run()
    con = db.conectar("gym.db")
    nuevo = db.id_de_ejercicio(con, "Remo Meadows")
    original = next(
        (e["rep_min"], e["rep_max"]) for e in db.listar_ejercicios(con) if e["id"] == nuevo)
    db.cambiar_modo(con, nuevo, "fuerza")
    con.close()
    app.run()
    assert not app.exception
    (propuesta,) = [b for b in app.get("link_button") if b.proto.label == "📨 Proponer"]
    cuerpo = parse_qs(urlparse(propuesta.proto.url).query)["body"][0]
    assert f'"rep_min": {original[0]}, "rep_max": {original[1]}' in cuerpo


def test_agregar_ejercicio_repetido_muestra_error(app):
    caja = _expander_agregar(app)
    next(t for t in caja.text_input if t.label == "Nombre").input("press de BANCA")
    next(b for b in caja.button if b.label == "Agregar").click().run()
    assert [e.value for e in app.error] == ["Ya existe «Press de banca»."]


def test_borrar_provisional_pide_confirmar(app):
    caja = _expander_agregar(app)
    next(t for t in caja.text_input if t.label == "Nombre").input("Remo Meadows")
    next(b for b in caja.button if b.label == "Agregar").click().run()
    borrar = next(b for b in app.button if b.label == "🗑️ Borrar")
    assert borrar.disabled
    next(c for c in app.checkbox if c.label == "Borrar también sus series").check().run()
    next(b for b in app.button if b.label == "🗑️ Borrar").click().run()
    con = db.conectar("gym.db")
    assert db.id_de_ejercicio(con, "Remo Meadows") is None
    con.close()


def test_guardar_serie_registra_la_hora_y_muestra_la_sesion(app):
    elegir(app, 1)
    next(b for b in app.button if b.label == "Guardar serie").click().run()
    con = db.conectar("gym.db")
    (hora,) = con.execute("SELECT hora FROM series").fetchone()
    con.close()
    assert hora is not None and len(hora) == 5  # 'HH:MM'
    assert any(c.value.startswith("⏱️ Sesión: desde las") for c in app.caption)


def test_serie_de_un_dia_pasado_no_guarda_hora(app):
    next(d for d in app.date_input if d.label == "Fecha").set_value(datetime.date(2026, 12, 1)).run()
    elegir(app, 1)
    next(b for b in app.button if b.label == "Guardar serie").click().run()
    con = db.conectar("gym.db")
    assert con.execute("SELECT hora FROM series").fetchone() == (None,)
    con.close()

# ---------- Fase 2: interruptor general kg/lb (solo para mostrar) ----------

def test_mostrar_en_lb_sin_cambiar_la_unidad_de_ingreso(app):
    app.sidebar.radio[0].set_value("Ejemplo").run()
    elegir(app, 1)  # Press de banca, se ingresa en kg
    next(r for r in app.radio if r.label == "Mostrar pesos en").set_value("lb").run()
    assert not app.exception
    ultima_vez = next(m.value for m in app.markdown if m.value.startswith("**Última vez"))
    assert "lb" in ultima_vez and "kg" not in ultima_vez
    assert any(n.label == "Peso (kg)" for n in app.number_input)  # se sigue ingresando en kg
    assert any("Mostrando pesos en lb" in c.value for c in app.caption)
    con = db.conectar("ejemplo.db")
    assert db.listar_ejercicios(con)[0]["unidad_ingreso"] == "kg"  # no se guardó nada
    con.close()

def test_la_vista_kg_lb_se_recuerda_al_volver_a_abrir(app):
    next(r for r in app.radio if r.label == "Mostrar pesos en").set_value("lb").run()
    reabierta = AppTest.from_file(APP, default_timeout=30)  # como cerrar y abrir la app
    reabierta.run()
    assert next(r for r in reabierta.radio if r.label == "Mostrar pesos en").value == "lb"


def test_ajustar_el_salto_y_volver_al_de_configuracion(app):
    elegir(app, 1)  # Press de banca: salto 5 kg en configuracion.py
    boton = next(b for b in app.button if b.label == "Guardar salto")
    assert boton.disabled  # sin cambios, no hay nada que guardar
    next(n for n in app.number_input if n.label == "Salto (kg)").set_value(2.5).run()
    next(b for b in app.button if b.label == "Guardar salto").click().run()
    assert not app.exception
    con = db.conectar("gym.db")
    assert db.config_de_ejercicio(con, 1).incremento_kg == 2.5
    next(b for b in app.button if b.label == "Volver al de configuracion.py").click().run()
    assert db.config_de_ejercicio(con, 1).incremento_kg == 5.0
    con.close()

# ---------- Fase 3 ----------

def _widget_por_key(app, tipo, contiene):
    return next(w for w in app.get(tipo) if w.key and contiene in w.key)


def test_cambiar_a_modo_fuerza_desde_opciones(app):
    elegir(app, 1)  # Press de banca (hipertrofia 6–10)
    _widget_por_key(app, "button_group", "_modo_").set_value("fuerza").run()
    assert not app.exception
    assert any(c.value.startswith("Modo fuerza · rango 3–6 · descanso 3 a 5 min") for c in app.caption)
    con = db.conectar("gym.db")
    assert db.parametros_del_modo(con, 1)["modo"] == "fuerza"
    con.close()


def _botones_calentamiento(app):
    return [b for b in app.button if b.key and "_calentamiento_" in b.key]


def test_calentamiento_antes_de_la_primera_serie_con_descanso_entre_ellas(app):
    app.sidebar.radio[0].set_value("Ejemplo").run()
    elegir(app, 1)  # Banca de ejemplo: sugiere subir a 65 kg
    # 40 % de 65 = 26 -> 25 kg; 80 % = 52 -> 50 kg (múltiplos de 5 que no se pasan)
    assert [b.label for b in _botones_calentamiento(app)] == ["25 kg × 6", "50 kg × 6"]
    _botones_calentamiento(app)[0].click().run()
    assert not app.exception
    assert app.session_state["descanso"]["segundos"] == 60  # descanso corto entre calentamientos
    assert [b.label for b in _botones_calentamiento(app)] == ["✅ 25 kg × 6", "50 kg × 6"]
    _botones_calentamiento(app)[1].click().run()
    assert app.session_state["descanso"]["segundos"] == 90  # antes de la primera serie de trabajo


def test_aislados_no_muestran_calentamiento(app):
    app.sidebar.radio[0].set_value("Ejemplo").run()
    elegir(app, 2)  # Pull over (aislado)
    assert _botones_calentamiento(app) == []


def test_guardar_serie_inicia_el_temporizador_con_el_descanso_del_modo(app):
    elegir(app, 1)  # Press de banca: compuesto, hipertrofia -> 180 s
    assert "descanso" not in app.session_state
    app.number_input[0].set_value(60.0)
    app.button[0].click().run()  # Guardar serie
    assert not app.exception
    assert app.session_state["descanso"]["segundos"] == 180
    primer_token = app.session_state["descanso"]["token"]
    app.button[0].click().run()  # otra serie: cuenta nueva
    assert app.session_state["descanso"]["token"] != primer_token


def test_abre_en_el_ultimo_ejercicio_que_usaste(app, tmp_path):
    elegir(app, 5)  # cualquiera que no sea el primero de la lista
    assert not app.exception
    otra = AppTest.from_file(APP, default_timeout=30)  # «volver a abrir la app» (misma carpeta, mismo gym.db)
    otra.run()
    assert selector(otra)["elegido"] == 5


def test_si_el_filtro_esconde_el_ultimo_parte_en_el_primero(app):
    con = db.conectar("gym.db")
    banca = db.id_de_ejercicio(con, "Press de banca")
    con.close()
    elegir(app, banca)
    app.get("button_group")[0].set_value("Lower").run()  # la banca no está en Lower
    assert not app.exception
    datos = selector(app)
    assert datos["elegido"] == datos["opciones"][0]["id"]  # el primero de Lower
