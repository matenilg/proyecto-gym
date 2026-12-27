import pytest

from base_ejercicios import RANGO_SUGERIDO, buscar, disponibles, etiqueta, video_de
from base_ejercicios_datos import BASE
from configuracion import EJERCICIOS
from nuevo_ejercicio import EQUIPOS, GRUPOS, armar_ejercicio, clave, normalizar_video, validar


def test_la_base_es_grande_y_sin_nombres_repetidos():
    assert len(BASE) > 400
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


def test_buscar_sin_tildes_en_espanol_ingles_o_musculo():
    con_tilde = {e["nombre"] for e in buscar("cuádriceps")}
    assert con_tilde and con_tilde == {e["nombre"] for e in buscar("CUADRICEPS")}
    assert "Press de banca con barra agarre medio" in {e["nombre"] for e in buscar("bench press medium")}


def test_buscar_exige_todas_las_palabras():
    resultados = buscar("curl martillo polea")
    assert resultados and all("martillo" in e["nombre"].lower() for e in resultados)
    assert buscar("   ") == []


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


def test_etiqueta():
    assert etiqueta(BASE[0]).count(" · ") == 2
