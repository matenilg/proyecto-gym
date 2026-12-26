import pytest

import db
import respaldo
from configuracion import cargar_configuracion


def crear_base(ruta, repeticiones):
    """Base con la configuración y una serie de banca con esas repeticiones."""
    con = db.conectar(str(ruta))
    cargar_configuracion(con)
    sesion = db.sesion_de_fecha(con, "2026-12-26")
    db.registrar_serie(con, sesion, db.id_de_ejercicio(con, "Press de banca"), 60, repeticiones, 2)
    con.close()


def repeticiones_guardadas(ruta):
    con = db.conectar(str(ruta))
    filas = [f[0] for f in con.execute("SELECT repeticiones FROM series")]
    con.close()
    return filas


def test_exportar_y_restaurar_ida_y_vuelta(tmp_path):
    base = tmp_path / "gym.db"
    crear_base(base, 10)
    datos = respaldo.exportar(str(base))
    assert respaldo.es_respaldo_valido(datos)

    # Se "pierden" los datos: la base queda con otra cosa.
    base.unlink()
    crear_base(base, 99)

    copia = respaldo.restaurar(str(base), datos)
    assert repeticiones_guardadas(base) == [10]           # volvió el respaldo
    assert repeticiones_guardadas(copia) == [99]          # y quedó copia de lo que había


def test_restaurar_sin_base_previa(tmp_path):
    origen = tmp_path / "origen.db"
    crear_base(origen, 8)
    destino = tmp_path / "nuevo.db"
    assert respaldo.restaurar(str(destino), respaldo.exportar(str(origen))) is None
    assert repeticiones_guardadas(destino) == [8]


def test_rechaza_un_archivo_que_no_es_sqlite(tmp_path):
    assert not respaldo.es_respaldo_valido(b"hola, no soy una base de datos")
    with pytest.raises(ValueError):
        respaldo.restaurar(str(tmp_path / "gym.db"), b"basura")


def test_rechaza_una_base_sqlite_de_otra_app(tmp_path):
    otra = tmp_path / "otra.db"
    con = db.conectar(str(otra))
    con.execute("CREATE TABLE clientes (id INTEGER)")
    con.commit()
    con.close()
    assert not respaldo.es_respaldo_valido(otra.read_bytes())


def test_nombre_de_archivo():
    assert respaldo.nombre_archivo("2026-12-26") == "gym_respaldo_2026-12-26.db"
