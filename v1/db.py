"""Base de datos SQLite: crear tablas, guardar y leer.

Todas las funciones reciben la conexión como parámetro, así sirven igual en el PC,
en el teléfono (stlite, ruta en /mnt) y en las pruebas (base en memoria).
Todos los pesos se guardan en kg.
"""

import sqlite3
import sys

from progresion import ConfigEjercicio, Serie, Sesion

ESQUEMA = """
CREATE TABLE IF NOT EXISTS modos (
    id                 INTEGER PRIMARY KEY,
    nombre             TEXT NOT NULL UNIQUE,
    rep_min            INTEGER NOT NULL,
    rep_max            INTEGER NOT NULL,
    rir_min            INTEGER NOT NULL,
    rir_max            INTEGER NOT NULL,
    descanso_compuesto TEXT NOT NULL,
    descanso_aislado   TEXT NOT NULL,
    fuente             TEXT NOT NULL,
    descanso_compuesto_seg INTEGER,  -- con cuánto parte el temporizador de descanso
    descanso_aislado_seg   INTEGER
);

CREATE TABLE IF NOT EXISTS ejercicios (
    id             INTEGER PRIMARY KEY,
    nombre         TEXT NOT NULL UNIQUE,
    modo_id        INTEGER NOT NULL REFERENCES modos(id),
    rep_min        INTEGER NOT NULL,
    rep_max        INTEGER NOT NULL,
    incremento_kg  REAL NOT NULL CHECK (incremento_kg > 0),
    unidad_ingreso TEXT NOT NULL CHECK (unidad_ingreso IN ('kg', 'lb')),
    mancuernas     INTEGER NOT NULL CHECK (mancuernas IN (0, 1, 2)),
    tipo           TEXT NOT NULL CHECK (tipo IN ('compuesto', 'aislado')),
    grupo          TEXT CHECK (grupo IN ('push', 'pull', 'legs', 'core')),
    suma_peso_corporal INTEGER NOT NULL DEFAULT 0 CHECK (suma_peso_corporal IN (0, 1)),
    video          TEXT,
    provisional    INTEGER NOT NULL DEFAULT 0 CHECK (provisional IN (0, 1)),  -- agregado desde la app
    incremento_propio REAL CHECK (incremento_propio IS NULL OR incremento_propio > 0),  -- ajustado en la app
    modo_propio_id INTEGER REFERENCES modos(id),  -- elegido en la app (ej. fuerza); manda sobre modo_id
    de_base        INTEGER NOT NULL DEFAULT 0 CHECK (de_base IN (0, 1))  -- vino de la base grande (Fase 3)
);

CREATE TABLE IF NOT EXISTS ajustes (  -- preferencias de la app (ej. unidad para mostrar)
    clave TEXT PRIMARY KEY,
    valor TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS peso_corporal (
    id      INTEGER PRIMARY KEY,
    fecha   TEXT NOT NULL UNIQUE,  -- un registro por día
    peso_kg REAL NOT NULL CHECK (peso_kg > 0)
);

CREATE TABLE IF NOT EXISTS sesiones (
    id    INTEGER PRIMARY KEY,
    fecha TEXT NOT NULL  -- formato 'AAAA-MM-DD'
);

CREATE TABLE IF NOT EXISTS series (
    id           INTEGER PRIMARY KEY,
    sesion_id    INTEGER NOT NULL REFERENCES sesiones(id),
    ejercicio_id INTEGER NOT NULL REFERENCES ejercicios(id),
    orden        INTEGER NOT NULL,
    peso_kg      REAL NOT NULL CHECK (peso_kg >= 0),
    repeticiones INTEGER NOT NULL CHECK (repeticiones > 0),
    rir          INTEGER NOT NULL CHECK (rir >= 0),
    hora         TEXT  -- 'HH:MM' local al guardarla en la app; NULL si se importó o es de otro día
);
"""


def carpeta_de_datos(plataforma: str = sys.platform) -> str:
    """Dónde guardar las bases.

    En el teléfono la app corre con stlite (Python en el navegador, plataforma
    'emscripten'): ahí solo /mnt sobrevive a cerrar el navegador. En el PC, la carpeta actual.
    """
    return "/mnt" if plataforma == "emscripten" else "."


def rutas_de_bases(plataforma: str = sys.platform) -> dict[str, str]:
    """Bases que ofrece la app. En el teléfono solo la real: la de ejemplo confundiría en el gym."""
    carpeta = carpeta_de_datos(plataforma)
    rutas = {"Real": f"{carpeta}/gym.db"}
    if plataforma != "emscripten":
        rutas["Ejemplo"] = f"{carpeta}/ejemplo.db"
    return rutas


def conectar(ruta: str) -> sqlite3.Connection:
    """Abre la base y activa las llaves foráneas (SQLite las trae apagadas)."""
    conexion = sqlite3.connect(ruta)
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion


def crear_tablas(conexion: sqlite3.Connection) -> None:
    conexion.executescript(ESQUEMA)
    migrar(conexion)
    conexion.commit()


# Columnas agregadas después de crear cada tabla (tabla -> {nombre -> definición}), en orden.
COLUMNAS_NUEVAS = {
    "ejercicios": {
        "grupo": "TEXT CHECK (grupo IN ('push', 'pull', 'legs', 'core'))",  # Fase 2: filtro por día
        "suma_peso_corporal": "INTEGER NOT NULL DEFAULT 0 CHECK (suma_peso_corporal IN (0, 1))",  # 1RM
        "video": "TEXT",  # Fase 2: link al video de técnica
        "provisional": "INTEGER NOT NULL DEFAULT 0 CHECK (provisional IN (0, 1))",  # agregado en la app
        # Salto ajustado en la app: tiene prioridad sobre incremento_kg (que viene de configuracion.py).
        "incremento_propio": "REAL CHECK (incremento_propio IS NULL OR incremento_propio > 0)",
        "modo_propio_id": "INTEGER REFERENCES modos(id)",  # Fase 3: modo fuerza por ejercicio
        "de_base": "INTEGER NOT NULL DEFAULT 0 CHECK (de_base IN (0, 1))",  # Fase 3: vino de la base grande
    },
    "modos": {
        "descanso_compuesto_seg": "INTEGER",  # Fase 3: temporizador de descanso
        "descanso_aislado_seg": "INTEGER",
    },
    "series": {
        "hora": "TEXT",  # Fase 2: hora de inicio y fin de la sesión
    },
}


def migrar(conexion: sqlite3.Connection) -> None:
    """Pone al día las bases creadas con una versión anterior del esquema.

    CREATE TABLE IF NOT EXISTS no modifica una tabla que ya existe: las columnas
    nuevas hay que agregarlas aparte, sin tocar los datos.
    """
    # Una tabla nueva (ej. peso_corporal) la crea solo el CREATE TABLE IF NOT EXISTS del esquema.
    for tabla, nuevas in COLUMNAS_NUEVAS.items():
        columnas = {fila[1] for fila in conexion.execute(f"PRAGMA table_info({tabla})")}
        for columna, definicion in nuevas.items():
            if columna not in columnas:
                conexion.execute(f"ALTER TABLE {tabla} ADD COLUMN {columna} {definicion}")


# ---------- Guardar ----------

def guardar_modo(conexion, nombre, rep_min, rep_max, rir_min, rir_max,
                 descanso_compuesto, descanso_aislado, fuente,
                 descanso_compuesto_seg=None, descanso_aislado_seg=None) -> int:
    """Crea el modo, o lo actualiza si ya existe uno con ese nombre. Devuelve su id."""
    conexion.execute(
        """INSERT INTO modos (nombre, rep_min, rep_max, rir_min, rir_max,
                              descanso_compuesto, descanso_aislado, fuente,
                              descanso_compuesto_seg, descanso_aislado_seg)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
           ON CONFLICT (nombre) DO UPDATE SET
               rep_min = excluded.rep_min, rep_max = excluded.rep_max,
               rir_min = excluded.rir_min, rir_max = excluded.rir_max,
               descanso_compuesto = excluded.descanso_compuesto,
               descanso_aislado = excluded.descanso_aislado,
               fuente = excluded.fuente,
               descanso_compuesto_seg = excluded.descanso_compuesto_seg,
               descanso_aislado_seg = excluded.descanso_aislado_seg""",
        (nombre, rep_min, rep_max, rir_min, rir_max,
         descanso_compuesto, descanso_aislado, fuente, descanso_compuesto_seg, descanso_aislado_seg),
    )
    conexion.commit()
    (modo_id,) = conexion.execute(
        "SELECT id FROM modos WHERE nombre = ?", (nombre,)
    ).fetchone()
    return modo_id


def guardar_ejercicio(conexion, nombre, modo_id, rep_min, rep_max, incremento_kg,
                      unidad_ingreso, mancuernas, tipo, grupo=None,
                      suma_peso_corporal=False, video=None, provisional=False, de_base=False,
                      confirmar=True) -> int:
    """Crea el ejercicio, o lo actualiza si ya existe uno con ese nombre. Devuelve su id.

    Su rango debe quedar dentro del rango del modo.
    """
    fila = conexion.execute(
        "SELECT rep_min, rep_max FROM modos WHERE id = ?", (modo_id,)
    ).fetchone()
    if fila is None:
        raise ValueError(f"No existe el modo con id {modo_id}.")
    modo_min, modo_max = fila
    if not (modo_min <= rep_min <= rep_max <= modo_max):
        raise ValueError(
            f"El rango {rep_min}–{rep_max} debe estar dentro del rango "
            f"del modo ({modo_min}–{modo_max})."
        )

    conexion.execute(
        """INSERT INTO ejercicios (nombre, modo_id, rep_min, rep_max, incremento_kg,
                                   unidad_ingreso, mancuernas, tipo, grupo,
                                   suma_peso_corporal, video, provisional, de_base)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
           ON CONFLICT (nombre) DO UPDATE SET
               modo_id = excluded.modo_id,
               rep_min = excluded.rep_min, rep_max = excluded.rep_max,
               incremento_kg = excluded.incremento_kg,
               mancuernas = excluded.mancuernas, tipo = excluded.tipo,
               grupo = excluded.grupo,
               suma_peso_corporal = excluded.suma_peso_corporal,
               video = excluded.video,
               provisional = excluded.provisional,
               de_base = excluded.de_base""",
        # unidad_ingreso NO se actualiza: la de configuracion.py es solo la inicial;
        # después manda la que elijas en la app (cambiar_unidad).
        # provisional: al pasar un ejercicio de la app a configuracion.py queda en 0 (aceptado).
        (nombre, modo_id, rep_min, rep_max, incremento_kg,
         unidad_ingreso, mancuernas, tipo, grupo, int(suma_peso_corporal), video, int(provisional),
         int(de_base)),
    )
    if confirmar:  # confirmar=False: el que llama hace un solo commit al final (cargar cientos de una vez)
        conexion.commit()
    return id_de_ejercicio(conexion, nombre)


def crear_sesion(conexion, fecha: str) -> int:
    cursor = conexion.execute("INSERT INTO sesiones (fecha) VALUES (?)", (fecha,))
    conexion.commit()
    return cursor.lastrowid


def sesion_de_fecha(conexion, fecha: str) -> int:
    """La sesión de ese día; si no existe, la crea."""
    sesion_id = buscar_sesion(conexion, fecha)
    if sesion_id is None:
        sesion_id = crear_sesion(conexion, fecha)
    return sesion_id


def cambiar_unidad(conexion, ejercicio_id, unidad: str) -> None:
    conexion.execute(
        "UPDATE ejercicios SET unidad_ingreso = ? WHERE id = ?", (unidad, ejercicio_id)
    )
    conexion.commit()


def borrar_serie(conexion, serie_id) -> None:
    conexion.execute("DELETE FROM series WHERE id = ?", (serie_id,))
    conexion.commit()


def registrar_serie(conexion, sesion_id, ejercicio_id, peso_kg, repeticiones, rir,
                    hora: str | None = None) -> int:
    """Guarda una serie. El orden (1, 2, 3...) se calcula solo dentro de la sesión y el ejercicio.

    hora: 'HH:MM' local, para saber cuándo empezó y terminó la sesión.
    """
    (cantidad,) = conexion.execute(
        "SELECT COUNT(*) FROM series WHERE sesion_id = ? AND ejercicio_id = ?",
        (sesion_id, ejercicio_id),
    ).fetchone()
    cursor = conexion.execute(
        """INSERT INTO series (sesion_id, ejercicio_id, orden, peso_kg, repeticiones, rir, hora)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (sesion_id, ejercicio_id, cantidad + 1, peso_kg, repeticiones, rir, hora),
    )
    conexion.commit()
    return cursor.lastrowid


# ---------- Leer ----------

def id_de_ejercicio(conexion, nombre: str) -> int | None:
    fila = conexion.execute(
        "SELECT id FROM ejercicios WHERE nombre = ?", (nombre,)
    ).fetchone()
    return fila[0] if fila else None


def buscar_sesion(conexion, fecha: str) -> int | None:
    fila = conexion.execute(
        "SELECT id FROM sesiones WHERE fecha = ? ORDER BY id LIMIT 1", (fecha,)
    ).fetchone()
    return fila[0] if fila else None


# El modo que manda: el elegido en la app (modo_propio_id) o, si no hay, el de configuracion.py.
# Con un modo elegido en la app, el rango de reps es el de ESE modo (el del ejercicio es de hipertrofia).
_MODO_EFECTIVO = "JOIN modos AS m ON m.id = COALESCE(e.modo_propio_id, e.modo_id)"
_REP_MIN = "CASE WHEN e.modo_propio_id IS NULL THEN e.rep_min ELSE m.rep_min END"
_REP_MAX = "CASE WHEN e.modo_propio_id IS NULL THEN e.rep_max ELSE m.rep_max END"


def listar_ejercicios(conexion) -> list[dict]:
    filas = conexion.execute(
        f"""SELECT e.id, e.nombre, {_REP_MIN}, {_REP_MAX}, COALESCE(e.incremento_propio, e.incremento_kg),
                  e.unidad_ingreso, e.tipo, e.grupo, e.mancuernas, e.suma_peso_corporal, e.video, e.provisional,
                  e.incremento_propio, e.incremento_kg, m.nombre, e.modo_propio_id, e.de_base,
                  e.rep_min, e.rep_max
           FROM ejercicios AS e {_MODO_EFECTIVO} ORDER BY e.id"""
    ).fetchall()
    columnas = ["id", "nombre", "rep_min", "rep_max", "incremento_kg", "unidad_ingreso", "tipo", "grupo",
                "mancuernas", "suma_peso_corporal", "video", "provisional",
                "incremento_propio", "incremento_config",  # incremento_kg = el que se usa
                "modo", "modo_propio_id", "de_base",  # rep_min/rep_max = los del modo que manda
                "rep_min_config", "rep_max_config"]  # el rango original del ejercicio, aunque ahora use otro modo
    return [dict(zip(columnas, fila)) for fila in filas]


def series_de_sesion(conexion, sesion_id, ejercicio_id) -> list[tuple[int, Serie]]:
    """Series de un ejercicio en una sesión, en orden. Cada una con su id (para poder borrarla)."""
    filas = conexion.execute(
        """SELECT id, peso_kg, repeticiones, rir FROM series
           WHERE sesion_id = ? AND ejercicio_id = ?
           ORDER BY orden""",
        (sesion_id, ejercicio_id),
    ).fetchall()
    return [(serie_id, Serie(peso, reps, rir)) for serie_id, peso, reps, rir in filas]


def ultima_serie(conexion, ejercicio_id) -> Serie | None:
    """La serie más reciente del ejercicio (para prellenar el formulario)."""
    historial = historial_de_ejercicio(conexion, ejercicio_id)
    return historial[-1][-1] if historial else None


def config_de_ejercicio(conexion, ejercicio_id) -> ConfigEjercicio:
    """La configuración que necesita la regla de progresión."""
    fila = conexion.execute(
        f"""SELECT {_REP_MIN}, {_REP_MAX}, COALESCE(e.incremento_propio, e.incremento_kg), m.rir_min,
                   e.unidad_ingreso
           FROM ejercicios AS e {_MODO_EFECTIVO}
           WHERE e.id = ?""",
        (ejercicio_id,),
    ).fetchone()
    if fila is None:
        raise ValueError(f"No existe el ejercicio con id {ejercicio_id}.")
    rep_min, rep_max, incremento_kg, rir_min, unidad = fila
    return ConfigEjercicio(rep_min, rep_max, incremento_kg, rir_min, unidad)


def parametros_del_modo(conexion, ejercicio_id) -> dict:
    """Descanso sugerido (según compuesto/aislado) y fuente del modo que manda en el ejercicio."""
    fila = conexion.execute(
        f"""SELECT m.nombre, e.tipo, m.descanso_compuesto, m.descanso_aislado, m.fuente,
                   m.descanso_compuesto_seg, m.descanso_aislado_seg
           FROM ejercicios AS e {_MODO_EFECTIVO}
           WHERE e.id = ?""",
        (ejercicio_id,),
    ).fetchone()
    modo, tipo, descanso_compuesto, descanso_aislado, fuente, seg_compuesto, seg_aislado = fila
    compuesto = tipo == "compuesto"
    return {"modo": modo, "tipo": tipo, "fuente": fuente,
            "descanso": descanso_compuesto if compuesto else descanso_aislado,
            "descanso_seg": seg_compuesto if compuesto else seg_aislado}  # None si el modo no lo trae


def _sesiones_con_fecha(conexion, ejercicio_id, antes_de: str | None) -> list[tuple[str, Sesion]]:
    """Base común: [(fecha, [Serie, ...]), ...] de la más antigua a la más reciente.

    antes_de='AAAA-MM-DD' deja fuera esa fecha y las posteriores.
    """
    consulta = """SELECT s.sesion_id, se.fecha, s.peso_kg, s.repeticiones, s.rir
                  FROM series AS s
                  JOIN sesiones AS se ON se.id = s.sesion_id
                  WHERE s.ejercicio_id = ?"""
    parametros = [ejercicio_id]
    if antes_de is not None:
        consulta += " AND se.fecha < ?"
        parametros.append(antes_de)
    consulta += " ORDER BY se.fecha, se.id, s.orden"

    resultado: list[tuple[str, Sesion]] = []
    sesion_actual = None
    for sesion_id, fecha, peso_kg, repeticiones, rir in conexion.execute(consulta, parametros):
        if sesion_id != sesion_actual:  # empieza una sesión nueva
            resultado.append((fecha, []))
            sesion_actual = sesion_id
        resultado[-1][1].append(Serie(peso_kg, repeticiones, rir))
    return resultado


def historial_de_ejercicio(conexion, ejercicio_id, antes_de: str | None = None) -> list[Sesion]:
    """Sesiones de un ejercicio, de la más antigua a la más reciente.

    Devuelve el formato que recibe sugerir_proxima_sesion: una lista de sesiones,
    y cada sesión es una lista de Serie. Con antes_de, solo las anteriores a esa fecha
    (para sugerir lo de hoy sin contar las series que ya hiciste hoy).
    """
    return [series for _, series in _sesiones_con_fecha(conexion, ejercicio_id, antes_de)]


def ultima_sesion(conexion, ejercicio_id, antes_de: str | None = None) -> tuple[str, Sesion] | None:
    """(fecha, series) de la sesión más reciente del ejercicio, o None si no hay."""
    sesiones = _sesiones_con_fecha(conexion, ejercicio_id, antes_de)
    return sesiones[-1] if sesiones else None


def sesiones_de_ejercicio(conexion, ejercicio_id) -> list[tuple[str, Sesion]]:
    """[(fecha, series), ...] de todas las sesiones del ejercicio (para métricas como el 1RM)."""
    return _sesiones_con_fecha(conexion, ejercicio_id, None)


# ---------- Peso corporal ----------

def guardar_peso_corporal(conexion, fecha: str, peso_kg: float) -> None:
    """Un registro por día: si ya había uno ese día, lo reemplaza."""
    conexion.execute(
        """INSERT INTO peso_corporal (fecha, peso_kg) VALUES (?, ?)
           ON CONFLICT (fecha) DO UPDATE SET peso_kg = excluded.peso_kg""",
        (fecha, peso_kg),
    )
    conexion.commit()


def borrar_peso_corporal(conexion, fecha: str) -> None:
    conexion.execute("DELETE FROM peso_corporal WHERE fecha = ?", (fecha,))
    conexion.commit()


def historial_peso_corporal(conexion) -> list[tuple[str, float]]:
    """[(fecha, peso_kg), ...] de la más antigua a la más reciente."""
    return conexion.execute("SELECT fecha, peso_kg FROM peso_corporal ORDER BY fecha").fetchall()


def progreso_de_ejercicio(conexion, ejercicio_id) -> list[dict]:
    """Una fila por sesión, para el gráfico: fecha, peso (kg) y repeticiones de la sesión."""
    return [
        {
            "fecha": fecha,
            "peso_kg": max(serie.peso_kg for serie in series),
            "reps_total": sum(serie.repeticiones for serie in series),
            "reps_max": max(serie.repeticiones for serie in series),
        }
        for fecha, series in _sesiones_con_fecha(conexion, ejercicio_id, None)
    ]

# ---------- Ejercicios agregados desde la app (provisionales) ----------

def id_del_modo(conexion, nombre: str) -> int | None:
    fila = conexion.execute("SELECT id FROM modos WHERE nombre = ?", (nombre,)).fetchone()
    return fila[0] if fila else None


def rango_del_modo(conexion, modo_id) -> tuple[int, int]:
    return conexion.execute("SELECT rep_min, rep_max FROM modos WHERE id = ?", (modo_id,)).fetchone()


def borrar_ejercicio_provisional(conexion, ejercicio_id) -> None:
    """Rechazar una propuesta: borra el ejercicio y sus series. Solo si es provisional."""
    fila = conexion.execute("SELECT provisional FROM ejercicios WHERE id = ?", (ejercicio_id,)).fetchone()
    if fila is None or fila[0] != 1:
        raise ValueError("Solo se pueden borrar ejercicios provisionales (agregados desde la app).")
    conexion.execute("DELETE FROM series WHERE ejercicio_id = ?", (ejercicio_id,))
    conexion.execute("DELETE FROM ejercicios WHERE id = ?", (ejercicio_id,))
    conexion.commit()


def renombrar_ejercicios(conexion, renombrados: dict[str, str]) -> None:
    """Cambia el nombre de los ejercicios guardados (viejo -> nuevo), conservando su id, series y ajustes.

    Si el nombre nuevo ya existe, no hace nada con ese par (no se juntan dos ejercicios).
    """
    for viejo, nuevo in renombrados.items():
        conexion.execute(
            "UPDATE ejercicios SET nombre = ? WHERE nombre = ? AND NOT EXISTS (SELECT 1 FROM ejercicios WHERE nombre = ?)",
            (nuevo, viejo, nuevo),
        )
    conexion.commit()


def borrar_ejercicios_de_base(conexion, nombres_que_quedan: list[str]) -> list[str]:
    """Limpieza de la base: borra los ejercicios que vinieron de la base y ya no están en ella, CON sus series.

    Decisión del usuario (27-12-2026, opción B): no se conservan. Nunca toca tus 38 ni los provisionales.
    No hace commit (lo hace quien la llama, junto con el resto de la carga). Devuelve los nombres borrados.
    """
    from nuevo_ejercicio import clave
    quedan = {clave(n) for n in nombres_que_quedan}
    filas = conexion.execute("SELECT id, nombre FROM ejercicios WHERE de_base = 1 AND provisional = 0").fetchall()
    salen = [(i, n) for i, n in filas if clave(n) not in quedan]
    for ejercicio_id, _ in salen:
        conexion.execute("DELETE FROM series WHERE ejercicio_id = ?", (ejercicio_id,))
        conexion.execute("DELETE FROM ejercicios WHERE id = ?", (ejercicio_id,))
    return [n for _, n in salen]


# ---------- Hora de la sesión ----------

def horas_de_fecha(conexion, fecha: str) -> list[str]:
    """Las horas registradas ese día (todas las series, de todos los ejercicios), ordenadas."""
    filas = conexion.execute(
        """SELECT series.hora FROM series JOIN sesiones ON sesiones.id = series.sesion_id
           WHERE sesiones.fecha = ? AND series.hora IS NOT NULL ORDER BY series.hora""",
        (fecha,),
    ).fetchall()
    return [hora for (hora,) in filas]

# ---------- Ajustes de la app ----------

def cambiar_incremento(conexion, ejercicio_id, incremento_kg: float | None) -> None:
    """Salto propio del ejercicio (en kg). None = volver al de configuracion.py."""
    conexion.execute("UPDATE ejercicios SET incremento_propio = ? WHERE id = ?", (incremento_kg, ejercicio_id))
    conexion.commit()


def leer_ajuste(conexion, clave: str, por_defecto: str) -> str:
    fila = conexion.execute("SELECT valor FROM ajustes WHERE clave = ?", (clave,)).fetchone()
    return fila[0] if fila else por_defecto


def guardar_ajuste(conexion, clave: str, valor: str) -> None:
    conexion.execute(
        "INSERT INTO ajustes (clave, valor) VALUES (?, ?) ON CONFLICT (clave) DO UPDATE SET valor = excluded.valor",
        (clave, valor),
    )
    conexion.commit()


def listar_modos(conexion) -> list[str]:
    return [nombre for (nombre,) in conexion.execute("SELECT nombre FROM modos ORDER BY id")]


def cambiar_modo(conexion, ejercicio_id, nombre_modo: str | None) -> None:
    """Elige el modo del ejercicio desde la app. None (o el mismo de configuracion.py) = volver al original."""
    modo_id = id_del_modo(conexion, nombre_modo) if nombre_modo else None
    if nombre_modo and modo_id is None:
        raise ValueError(f"No existe el modo «{nombre_modo}».")
    (original,) = conexion.execute("SELECT modo_id FROM ejercicios WHERE id = ?", (ejercicio_id,)).fetchone()
    conexion.execute("UPDATE ejercicios SET modo_propio_id = ? WHERE id = ?",
                     (None if modo_id == original else modo_id, ejercicio_id))
    conexion.commit()
