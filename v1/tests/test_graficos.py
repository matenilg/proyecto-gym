import pandas as pd
import pytest

from graficos import COLOR_LINEA, fechas_del_eje, grafico_linea, rango_eje


def tabla(valores):
    fechas = pd.to_datetime([f"2026-12-{d:02d}" for d in range(1, len(valores) + 1)])
    return pd.DataFrame({"Peso (kg)": valores}, index=pd.Index(fechas, name="Fecha"))


def test_el_eje_no_parte_en_cero():
    minimo, maximo = rango_eje([80, 81, 82])
    assert 79 < minimo < 80 and 82 < maximo < 83  # se ve el cambio de 80 a 82


def test_valores_iguales_dejan_la_linea_al_medio():
    minimo, maximo = rango_eje([60, 60, 60])
    assert minimo < 60 < maximo
    assert 60 - minimo == pytest.approx(maximo - 60)


def test_grafico_fechas_ddmm_color_lava_y_eje_ajustado():
    especificacion = grafico_linea(tabla([80, 81, 82]), "Peso (kg)").to_dict()
    capas = especificacion["layer"]
    assert {capa["mark"]["type"] for capa in capas} == {"line", "point"}
    assert all(capa["mark"]["color"] == COLOR_LINEA for capa in capas)
    codificacion = especificacion["encoding"] if "encoding" in especificacion else capas[0]["encoding"]
    assert codificacion["x"]["axis"]["format"] == "%d/%m"
    assert codificacion["y"]["scale"]["zero"] is False
    assert codificacion["tooltip"][1]["title"] == "Peso (kg)"  # el nombre real se ve al tocar un punto


def test_fechas_del_eje_como_maximo_4_y_parten_en_la_primera():
    fechas = list(range(1, 11))  # 10 sesiones
    elegidas = fechas_del_eje(fechas)
    assert len(elegidas) == 4 and elegidas[0] == 1 and elegidas[-1] == 10
    assert fechas_del_eje([1, 2, 3]) == [1, 2, 3]
