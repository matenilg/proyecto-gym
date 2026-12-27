import pytest

from calentamiento import series_calentamiento
from configuracion import INC_BARRA, INC_LASTRE, INC_MANCUERNA, INC_POLEA_MAQUINA
from unidades import kg_a_lb, lb_a_kg


def test_banca_60_kg():
    # 40 % = 24 -> 20 (la barra); 80 % = 48 -> 45 (múltiplo de 5 que no se pasa)
    assert series_calentamiento(60, INC_BARRA, 6, "Barra", "compuesto") == [(20, 6), (45, 6)]


def test_sentadilla_100_kg():
    assert series_calentamiento(100, INC_BARRA, 6, "Barra", "compuesto") == [(40, 6), (80, 6)]


def test_barra_sola_no_necesita_calentamiento():
    assert series_calentamiento(20, INC_BARRA, 6, "Barra", "compuesto") == []


def test_peso_bajo_no_repite_series():
    # 40 % y 80 % de 25 kg quedan ambos en la barra sola: una sola serie.
    assert series_calentamiento(25, INC_BARRA, 6, "Barra", "compuesto") == [(20, 6)]


def test_aislados_no_llevan_calentamiento():
    assert series_calentamiento(30, INC_POLEA_MAQUINA, 10, "Polea o máquina", "aislado") == []


def test_mancuernas_en_libras_redondea_a_5_lb():
    series = series_calentamiento(lb_a_kg(50), INC_MANCUERNA, 10, "Mancuernas", "compuesto")
    assert [(round(kg_a_lb(peso)), reps) for peso, reps in series] == [(20, 6), (40, 6)]


def test_en_fuerza_la_serie_pesada_no_pasa_del_minimo_del_rango():
    assert series_calentamiento(100, INC_BARRA, 3, "Barra", "compuesto") == [(40, 6), (80, 3)]


def test_dominadas_con_lastre_una_serie_sin_lastre():
    assert series_calentamiento(5, INC_LASTRE, 6, "Peso corporal + lastre", "compuesto") == [(0.0, 3)]


@pytest.mark.parametrize("peso", [0, -5])
def test_sin_peso_de_trabajo_no_hay_calentamiento(peso):
    assert series_calentamiento(peso, INC_LASTRE, 6, "Peso corporal + lastre", "compuesto") == []


def test_descanso_entre_calentamientos_y_antes_del_trabajo():
    from calentamiento import descanso_despues
    assert [descanso_despues(i, 2) for i in range(2)] == [60, 90]  # la última da paso a la serie de trabajo
    assert descanso_despues(0, 1) == 90
