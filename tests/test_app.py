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


def test_la_pantalla_carga_con_los_8_ejercicios(app):
    assert len(app.selectbox[0].options) == 8


def test_guardar_y_borrar_una_serie(app):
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
