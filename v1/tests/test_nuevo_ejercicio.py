from urllib.parse import parse_qs, urlparse

import pytest

import configuracion
import db
from configuracion import INC_LASTRE, INC_MANCUERNA, INC_POLEA_MAQUINA
from nuevo_ejercicio import (REPOSITORIO, armar_ejercicio, clave, linea_configuracion, linea_video,
                             normalizar_video, url_propuesta, validar)

RANGO = (6, 12)


def arnold(**cambios):
    datos = dict(nombre="Press Arnold", grupo="push", tipo="compuesto", equipo="Mancuernas",
                 mancuernas=2, rep_min=8, rep_max=12)
    datos.update(cambios)
    return armar_ejercicio(**datos)


# ---------- Armar ----------

def test_mancuernas_en_lb_con_saltos_de_5_lb():
    e = arnold()
    assert e["incremento_kg"] == INC_MANCUERNA
    assert e["unidad_ingreso"] == "lb" and e["mancuernas"] == 2
    assert "suma_peso_corporal" not in e


def test_mancuernas_se_ignora_si_no_es_con_mancuernas():
    assert arnold(equipo="Polea o máquina", mancuernas=2)["mancuernas"] == 0


def test_lastre_suma_peso_corporal():
    e = arnold(nombre="Chin-up", equipo="Peso corporal + lastre", grupo="pull")
    assert e["incremento_kg"] == INC_LASTRE and e["unidad_ingreso"] == "kg"
    assert e["suma_peso_corporal"] is True


def test_limpia_espacios_del_nombre():
    assert arnold(nombre="  Press   Arnold ")["nombre"] == "Press Arnold"


# ---------- Validar ----------

def test_valido():
    assert validar(arnold(), ["Press de banca"], RANGO) == []


def test_nombre_repetido_aunque_cambien_tildes_y_mayusculas():
    errores = validar(arnold(nombre="press de BANCA"), ["Press de banca"], RANGO)
    assert errores == ["Ya existe «Press de banca»."]
    assert clave("Extensión de Cuádriceps") == clave("extension de cuadriceps")


def test_nombre_vacio():
    assert validar(arnold(nombre="  "), [], RANGO) == ["Escribe el nombre del ejercicio (mínimo 3 letras)."]


@pytest.mark.parametrize("rep_min, rep_max", [(10, 8), (4, 8), (8, 15)])
def test_rango_invalido(rep_min, rep_max):
    assert len(validar(arnold(rep_min=rep_min, rep_max=rep_max), [], RANGO)) == 1


# ---------- Video ----------

@pytest.mark.parametrize("texto", [
    "https://www.youtube.com/watch?v=pLWGR3sMz2c",
    "https://youtu.be/pLWGR3sMz2c?si=AbCdEf123",          # botón Compartir del teléfono
    "https://m.youtube.com/watch?feature=share&v=pLWGR3sMz2c",
    "https://youtube.com/shorts/pLWGR3sMz2c",
    "  https://youtu.be/pLWGR3sMz2c  ",
])
def test_normaliza_links_de_youtube(texto):
    assert normalizar_video(texto) == "https://www.youtube.com/watch?v=pLWGR3sMz2c"


def test_video_vacio_es_none():
    assert normalizar_video("") is None


def test_video_que_no_es_de_youtube():
    with pytest.raises(ValueError):
        normalizar_video("https://example.com/video")


# ---------- Línea para configuracion.py y propuesta ----------

@pytest.mark.parametrize("cambios", [{}, {"equipo": "Peso corporal + lastre", "nombre": "Chin-up"},
                                     {"equipo": "Polea o máquina", "tipo": "aislado"}])
def test_la_linea_es_python_valido_y_da_el_mismo_ejercicio(cambios):
    e = arnold(**cambios)
    constantes = {n: getattr(configuracion, n) for n in ("INC_BARRA", "INC_MANCUERNA",
                                                         "INC_POLEA_MAQUINA", "INC_LASTRE")}
    assert eval(linea_configuracion(e).strip().rstrip(","), constantes) == e


def test_la_linea_usa_las_constantes_del_archivo():
    assert "INC_POLEA_MAQUINA" in linea_configuracion(arnold(equipo="Polea o máquina"))
    assert INC_POLEA_MAQUINA  # (la constante existe)


def test_url_propuesta_abre_un_issue_con_los_datos():
    video = "https://www.youtube.com/watch?v=pLWGR3sMz2c"
    url = url_propuesta(arnold(), video)
    partes = urlparse(url)
    assert url.startswith(f"{REPOSITORIO}/issues/new?")
    datos = parse_qs(partes.query)
    assert datos["title"] == ["Nuevo ejercicio: Press Arnold"]
    assert linea_configuracion(arnold()) in datos["body"][0]
    assert linea_video("Press Arnold", video) in datos["body"][0]


# ---------- Base de datos: provisional ----------

@pytest.fixture
def conexion():
    con = db.conectar(":memory:")
    configuracion.cargar_configuracion(con)
    yield con
    con.close()


def test_provisional_se_guarda_y_se_puede_borrar_con_sus_series(conexion):
    modo = db.id_del_modo(conexion, "hipertrofia")
    nuevo = db.guardar_ejercicio(conexion, modo_id=modo, provisional=True, **arnold())
    db.registrar_serie(conexion, db.sesion_de_fecha(conexion, "2026-12-26"), nuevo, 10, 10, 2)
    assert next(e for e in db.listar_ejercicios(conexion) if e["id"] == nuevo)["provisional"] == 1
    db.borrar_ejercicio_provisional(conexion, nuevo)
    assert db.id_de_ejercicio(conexion, "Press Arnold") is None


def test_no_se_puede_borrar_un_ejercicio_oficial(conexion):
    with pytest.raises(ValueError):
        db.borrar_ejercicio_provisional(conexion, db.id_de_ejercicio(conexion, "Press de banca"))


def test_aceptar_es_pasarlo_a_configuracion_y_conserva_sus_series(conexion, monkeypatch):
    modo = db.id_del_modo(conexion, "hipertrofia")
    nuevo = db.guardar_ejercicio(conexion, modo_id=modo, provisional=True, **arnold())
    db.registrar_serie(conexion, db.sesion_de_fecha(conexion, "2026-12-26"), nuevo, 10, 10, 2)
    monkeypatch.setattr(configuracion, "EJERCICIOS", configuracion.EJERCICIOS + [arnold()])
    configuracion.cargar_configuracion(conexion)
    aceptado = next(e for e in db.listar_ejercicios(conexion) if e["nombre"] == "Press Arnold")
    assert aceptado["id"] == nuevo and aceptado["provisional"] == 0
    assert len(db.historial_de_ejercicio(conexion, nuevo)) == 1


def test_en_modo_fuerza_se_conserva_el_rango_original_y_se_puede_aceptar(conexion, monkeypatch):
    def guardado():
        return next(e for e in db.listar_ejercicios(conexion) if e["nombre"] == "Press Arnold")

    modo = db.id_del_modo(conexion, "hipertrofia")
    nuevo = db.guardar_ejercicio(conexion, modo_id=modo, provisional=True, **arnold())
    db.cambiar_modo(conexion, nuevo, "fuerza")
    e = guardado()
    assert (e["rep_min"], e["rep_max"]) == (3, 6)  # el del modo elegido: lo usa la sugerencia
    assert (e["rep_min_config"], e["rep_max_config"]) == (8, 12)  # el original: va en la propuesta
    aceptado = {**arnold(), "rep_min": e["rep_min_config"], "rep_max": e["rep_max_config"]}
    monkeypatch.setattr(configuracion, "EJERCICIOS", configuracion.EJERCICIOS + [aceptado])
    configuracion.cargar_configuracion(conexion)  # antes: ValueError, la app no abría
    assert guardado()["provisional"] == 0 and guardado()["modo"] == "fuerza"  # sigue en fuerza


def test_salto_ajustado_se_escribe_legible():
    from unidades import lb_a_kg
    polea = arnold(equipo="Polea o máquina")
    polea["incremento_kg"] = lb_a_kg(7.5)
    linea = linea_configuracion(polea)
    assert "lb_a_kg(7.5)" in linea
    resultado = eval(linea.strip().rstrip(","), {"lb_a_kg": lb_a_kg})
    assert resultado["incremento_kg"] == pytest.approx(lb_a_kg(7.5))
    barra = arnold(equipo="Barra")
    barra["incremento_kg"] = 2.5
    assert '"incremento_kg": 2.5,' in linea_configuracion(barra)

@pytest.mark.parametrize("nombre", ['Press "Arnold"', "Curl \\ barra", "Remo T"])
def test_nombres_raros_no_rompen_la_linea(nombre):
    e = arnold(nombre=nombre)
    resultado = eval(linea_configuracion(e).strip().rstrip(","), {"INC_MANCUERNA": INC_MANCUERNA})
    assert resultado["nombre"] == nombre
    video = "https://www.youtube.com/watch?v=pLWGR3sMz2c"
    assert eval("{" + linea_video(nombre, video).strip().rstrip(",") + "}") == {nombre: video}


def test_link_de_busqueda_de_youtube_se_acepta():
    link = "https://m.youtube.com/results?search_query=remo+t%C3%A9cnica"
    assert normalizar_video(link) == "https://www.youtube.com/results?search_query=remo+t%C3%A9cnica"


def test_otra_pagina_de_youtube_no_se_acepta():
    with pytest.raises(ValueError):
        normalizar_video("https://www.youtube.com/feed/trending")
