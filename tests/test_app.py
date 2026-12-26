"""Pruebas de la pantalla con AppTest (viene con Streamlit): corre app.py sin navegador."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import db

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


def test_la_pantalla_carga_con_los_38_ejercicios(app):
    assert len(app.selectbox[0].options) == 38


def test_guardar_y_borrar_una_serie(app):
    app.selectbox[0].set_value(1).run()  # Press de banca (ya no es el primero de la lista)
    app.number_input[0].set_value(60.0)   # peso
    app.number_input[1].set_value(10)     # repeticiones
    app.button[0].click().run()           # Guardar serie
    assert not app.exception
    assert series_guardadas() == [(60.0, 10, 2)]

    app.button[1].click().run()           # Borrar última serie
    assert not app.exception
    assert series_guardadas() == []


def test_un_ejercicio_en_lb_se_guarda_en_kg(app):
    app.selectbox[0].set_value(2).run()   # Pull over (polea, en lb)
    app.number_input[0].set_value(40.0)
    app.button[0].click().run()
    assert not app.exception
    (peso_kg, _, _), = series_guardadas()
    assert peso_kg == pytest.approx(18.14, abs=0.01)  # 40 lb


def test_sugerencia_en_pantalla_con_datos_de_ejemplo(app):
    app.sidebar.radio[0].set_value("Ejemplo").run()
    app.selectbox[0].set_value(1).run()  # Press de banca (ya no es el primero de la lista)
    assert not app.exception
    # Press de banca (id 1): el escenario termina en 10/10/10 con RIR 2 -> subir a 65 kg.
    assert "Subir: 65 kg" in app.success[0].value
    assert "Última vez" in app.markdown[0].value


def test_sugerencia_en_libras(app):
    app.sidebar.radio[0].set_value("Ejemplo").run()
    app.selectbox[0].set_value(5).run()  # Elevaciones laterales (polea, lb): tope al fallo
    assert not app.exception
    assert "Mantener: 15 lb" in app.info[0].value
    assert "kg" not in app.info[0].value


def test_el_peso_se_prellena_con_la_sugerencia(app):
    app.sidebar.radio[0].set_value("Ejemplo").run()
    app.selectbox[0].set_value(1).run()  # Press de banca (ya no es el primero de la lista)
    assert app.number_input[0].value == 65  # banca: sugerencia subir a 65 kg

def test_grafico_de_progreso_y_tabla(app):
    app.sidebar.radio[0].set_value("Ejemplo").run()
    app.selectbox[0].set_value(1).run()  # Press de banca (ya no es el primero de la lista)
    app.toggle[0].set_value(True).run()  # "Ver como tabla"
    assert not app.exception
    tabla = app.dataframe[0].value
    assert len(tabla) == 5  # banca tiene 5 sesiones de ejemplo
    assert list(tabla.columns) == ["Peso (kg)", "Repeticiones totales", "1RM estimado (kg)"]
    assert list(tabla["Peso (kg)"]) == [60, 60, 60, 60, 60]


def test_grafico_con_una_sola_sesion_avisa(app):
    app.sidebar.radio[0].set_value("Ejemplo").run()
    app.selectbox[0].set_value(8).run()  # Extensión de cuádriceps: 1 sesión
    assert not app.exception
    assert any("al menos 2 sesiones" in m.value for m in app.markdown)

def test_boton_de_respaldo_en_la_barra_lateral(app):
    assert not app.exception
    assert len(app.get("download_button")) == 1  # la lógica del respaldo se prueba en test_respaldo.py

def test_al_subir_de_peso_las_reps_parten_del_minimo(app):
    app.sidebar.radio[0].set_value("Ejemplo").run()
    app.selectbox[0].set_value(1).run()  # Press de banca (ya no es el primero de la lista)
    # Banca: la sugerencia es subir a 65 kg; el rango es 6-10 -> se prellena con 6.
    assert app.number_input[1].value == 6


def test_si_no_sube_las_reps_son_las_de_la_ultima_serie(app):
    app.sidebar.radio[0].set_value("Ejemplo").run()
    app.selectbox[0].set_value(2).run()  # Pull over: mantener; última serie 12/11/10 -> 10
    assert app.number_input[1].value == 10

def test_importar_desde_notas_en_pantalla(app):
    app.text_area[0].set_value("22/12\nBanca 60x10, 60x9\nPress francés 30x10").run()
    assert not app.exception
    assert len(app.error) == 1  # "Press francés" no existe: no deja importar
    app.text_area[0].set_value("22/12\nBanca 60x10, 60x9").run()
    assert len(app.error) == 0
    boton = next(b for b in app.button if b.label.startswith("Importar"))
    boton.click().run()
    assert not app.exception
    assert series_guardadas() == [(60.0, 10, 2), (60.0, 9, 2)]

# ---------- Fase 2: filtro por tipo de día ----------

def nombres_en_selector(app):
    return list(app.selectbox[0].options)  # AppTest ya entrega los nombres formateados


def test_filtro_por_dia_por_defecto_todos(app):
    assert app.get("button_group")[0].value == "Todos"
    assert len(app.selectbox[0].options) == 38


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
    app.selectbox[0].set_value(4).run()  # Pull-up (suma peso corporal)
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
    app.selectbox[0].set_value(1).run()  # Press de banca
    assert not app.exception
    botones = [b for b in app.get("link_button") if b.proto.label == "▶️ Ver técnica"]
    assert len(botones) == 1
    assert botones[0].proto.url.startswith("https://www.youtube.com/watch?v=")