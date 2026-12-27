"""Los JSON de la v2 tienen que estar al día con configuracion.py y la base."""

from herramientas.exportar_a_v2 import ARCHIVOS, DESTINO, camel, como_texto


def test_camel():
    assert camel("rep_min") == "repMin"
    assert camel("descanso_compuesto_seg") == "descansoCompuestoSeg"
    assert camel("nombre") == "nombre"


def test_los_json_de_la_v2_estan_al_dia():
    for nombre, armar in ARCHIVOS.items():
        actual = (DESTINO / nombre).read_text(encoding="utf-8")
        assert actual == como_texto(armar()), (
            f"v2/src/datos/{nombre} está desactualizado: ejecuta herramientas\\exportar_a_v2.py")
