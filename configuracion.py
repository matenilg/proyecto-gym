"""Configuración REAL: el modo hipertrofia y mis ejercicios.

Este archivo es la fuente de verdad. Si algo cambia (ej. otro gym, otros incrementos),
se edita aquí y se vuelve a ejecutar cargar_configuracion: actualiza sin duplicar.

Ojo: quitar un ejercicio de EJERCICIOS NO lo borra de la base (se conserva su historial).
"""

import unicodedata

import db
from unidades import lb_a_kg

MODO_HIPERTROFIA = {
    "nombre": "hipertrofia",
    "rep_min": 6,
    "rep_max": 12,
    "rir_min": 1,
    "rir_max": 3,
    "descanso_compuesto": "2 a 3 min",
    "descanso_aislado": "1 a 2 min",
    # Detalle y links en FUENTES.md (revisado por el usuario el 26-12-2026).
    "fuente": (
        "Rango: convención; la hipertrofia es similar en muchos rangos si se entrena cerca "
        "del fallo (Schoenfeld 2017). RIR: escala de Zourdos 2016; el fallo no es superior "
        "(Refalo 2023). Descanso: 3 min favorece en compuestos (Schoenfeld 2016); "
        "en aislados, convención."
    ),
}

# Incrementos del gym actual (si cambias de gym, cambia estas líneas).
INC_BARRA = 5.0           # discos de 5 kg + un par de 2,5 kg -> salto mínimo +5 kg
INC_MANCUERNA = lb_a_kg(5)
INC_POLEA_MAQUINA = lb_a_kg(10)
INC_LASTRE = 2.5

# mancuernas: 0 = barra, polea, máquina o peso corporal; 1 = una mancuerna; 2 = dos.
# Pull-up y fondos: se registra solo el lastre. suma_peso_corporal=True hace que el 1RM
# estimado use peso corporal + lastre (si no se indica, es False).
#
# grupo: push, pull, legs o core. Es del EJERCICIO y no cambia.
# El tipo de día (Upper / Lower / Auxiliares) es del DÍA: ver GRUPOS_POR_DIA más abajo.
#
# Los 8 primeros van primero y en este orden: sus id (1 a 8) ya existen en bases creadas.
EJERCICIOS = [
    # ===== Los 8 iniciales =====
    {"nombre": "Press de banca", "rep_min": 6, "rep_max": 10, "incremento_kg": INC_BARRA,
     "unidad_ingreso": "kg", "mancuernas": 0, "tipo": "compuesto", "grupo": "push"},
    {"nombre": "Pull over", "rep_min": 10, "rep_max": 12, "incremento_kg": INC_POLEA_MAQUINA,
     "unidad_ingreso": "lb", "mancuernas": 0, "tipo": "aislado", "grupo": "pull"},
    {"nombre": "Remo", "rep_min": 6, "rep_max": 10, "incremento_kg": INC_BARRA,
     "unidad_ingreso": "kg", "mancuernas": 0, "tipo": "compuesto", "grupo": "pull"},
    {"nombre": "Pull-up", "rep_min": 6, "rep_max": 10, "incremento_kg": INC_LASTRE,
     "unidad_ingreso": "kg", "mancuernas": 0, "tipo": "compuesto", "grupo": "pull",
     "suma_peso_corporal": True},
    {"nombre": "Elevaciones laterales", "rep_min": 10, "rep_max": 12, "incremento_kg": INC_POLEA_MAQUINA,
     "unidad_ingreso": "lb", "mancuernas": 0, "tipo": "aislado", "grupo": "push"},
    {"nombre": "Curl bayesiano", "rep_min": 10, "rep_max": 12, "incremento_kg": INC_POLEA_MAQUINA,
     "unidad_ingreso": "lb", "mancuernas": 0, "tipo": "aislado", "grupo": "pull"},
    {"nombre": "Sentadilla búlgara", "rep_min": 10, "rep_max": 12, "incremento_kg": INC_MANCUERNA,
     "unidad_ingreso": "lb", "mancuernas": 2, "tipo": "compuesto", "grupo": "legs"},
    {"nombre": "Extensión de cuádriceps", "rep_min": 10, "rep_max": 12, "incremento_kg": INC_POLEA_MAQUINA,
     "unidad_ingreso": "lb", "mancuernas": 0, "tipo": "aislado", "grupo": "legs"},

    # ===== Push (pecho, hombro anterior/lateral, tríceps) =====
    {"nombre": "Press inclinado con mancuernas", "rep_min": 8, "rep_max": 12, "incremento_kg": INC_MANCUERNA,
     "unidad_ingreso": "lb", "mancuernas": 2, "tipo": "compuesto", "grupo": "push"},
    {"nombre": "Press inclinado con barra", "rep_min": 6, "rep_max": 10, "incremento_kg": INC_BARRA,
     "unidad_ingreso": "kg", "mancuernas": 0, "tipo": "compuesto", "grupo": "push"},
    {"nombre": "Press militar con barra", "rep_min": 6, "rep_max": 10, "incremento_kg": INC_BARRA,
     "unidad_ingreso": "kg", "mancuernas": 0, "tipo": "compuesto", "grupo": "push"},
    {"nombre": "Press de hombro con mancuernas", "rep_min": 8, "rep_max": 12, "incremento_kg": INC_MANCUERNA,
     "unidad_ingreso": "lb", "mancuernas": 2, "tipo": "compuesto", "grupo": "push"},
    {"nombre": "Press de pecho en máquina", "rep_min": 8, "rep_max": 12, "incremento_kg": INC_POLEA_MAQUINA,
     "unidad_ingreso": "lb", "mancuernas": 0, "tipo": "compuesto", "grupo": "push"},
    {"nombre": "Fondos en paralelas", "rep_min": 6, "rep_max": 10, "incremento_kg": INC_LASTRE,
     "unidad_ingreso": "kg", "mancuernas": 0, "tipo": "compuesto", "grupo": "push",
     "suma_peso_corporal": True},
    {"nombre": "Aperturas en polea", "rep_min": 10, "rep_max": 12, "incremento_kg": INC_POLEA_MAQUINA,
     "unidad_ingreso": "lb", "mancuernas": 0, "tipo": "aislado", "grupo": "push"},
    {"nombre": "Elevaciones laterales con mancuernas", "rep_min": 10, "rep_max": 12, "incremento_kg": INC_MANCUERNA,
     "unidad_ingreso": "lb", "mancuernas": 2, "tipo": "aislado", "grupo": "push"},
    {"nombre": "Extensión de tríceps en polea", "rep_min": 10, "rep_max": 12, "incremento_kg": INC_POLEA_MAQUINA,
     "unidad_ingreso": "lb", "mancuernas": 0, "tipo": "aislado", "grupo": "push"},
    {"nombre": "Extensión de tríceps sobre la cabeza", "rep_min": 10, "rep_max": 12, "incremento_kg": INC_POLEA_MAQUINA,
     "unidad_ingreso": "lb", "mancuernas": 0, "tipo": "aislado", "grupo": "push"},

    # ===== Pull (espalda, hombro posterior, bíceps) =====
    {"nombre": "Jalón al pecho", "rep_min": 8, "rep_max": 12, "incremento_kg": INC_POLEA_MAQUINA,
     "unidad_ingreso": "lb", "mancuernas": 0, "tipo": "compuesto", "grupo": "pull"},
    {"nombre": "Remo en polea sentado", "rep_min": 8, "rep_max": 12, "incremento_kg": INC_POLEA_MAQUINA,
     "unidad_ingreso": "lb", "mancuernas": 0, "tipo": "compuesto", "grupo": "pull"},
    {"nombre": "Remo con mancuerna a una mano", "rep_min": 8, "rep_max": 12, "incremento_kg": INC_MANCUERNA,
     "unidad_ingreso": "lb", "mancuernas": 1, "tipo": "compuesto", "grupo": "pull"},
    {"nombre": "Remo en máquina con pecho apoyado", "rep_min": 8, "rep_max": 12, "incremento_kg": INC_POLEA_MAQUINA,
     "unidad_ingreso": "lb", "mancuernas": 0, "tipo": "compuesto", "grupo": "pull"},
    {"nombre": "Face pull", "rep_min": 10, "rep_max": 12, "incremento_kg": INC_POLEA_MAQUINA,
     "unidad_ingreso": "lb", "mancuernas": 0, "tipo": "aislado", "grupo": "pull"},
    {"nombre": "Pájaros en máquina", "rep_min": 10, "rep_max": 12, "incremento_kg": INC_POLEA_MAQUINA,
     "unidad_ingreso": "lb", "mancuernas": 0, "tipo": "aislado", "grupo": "pull"},
    {"nombre": "Curl con barra", "rep_min": 8, "rep_max": 12, "incremento_kg": INC_BARRA,
     "unidad_ingreso": "kg", "mancuernas": 0, "tipo": "aislado", "grupo": "pull"},
    {"nombre": "Curl martillo", "rep_min": 8, "rep_max": 12, "incremento_kg": INC_MANCUERNA,
     "unidad_ingreso": "lb", "mancuernas": 2, "tipo": "aislado", "grupo": "pull"},
    {"nombre": "Curl inclinado con mancuernas", "rep_min": 10, "rep_max": 12, "incremento_kg": INC_MANCUERNA,
     "unidad_ingreso": "lb", "mancuernas": 2, "tipo": "aislado", "grupo": "pull"},

    # ===== Legs (piernas y glúteos) =====
    {"nombre": "Sentadilla con barra", "rep_min": 6, "rep_max": 10, "incremento_kg": INC_BARRA,
     "unidad_ingreso": "kg", "mancuernas": 0, "tipo": "compuesto", "grupo": "legs"},
    {"nombre": "Peso muerto rumano", "rep_min": 6, "rep_max": 10, "incremento_kg": INC_BARRA,
     "unidad_ingreso": "kg", "mancuernas": 0, "tipo": "compuesto", "grupo": "legs"},
    {"nombre": "Hip thrust con barra", "rep_min": 8, "rep_max": 12, "incremento_kg": INC_BARRA,
     "unidad_ingreso": "kg", "mancuernas": 0, "tipo": "compuesto", "grupo": "legs"},
    {"nombre": "Prensa de piernas", "rep_min": 8, "rep_max": 12, "incremento_kg": INC_POLEA_MAQUINA,
     "unidad_ingreso": "lb", "mancuernas": 0, "tipo": "compuesto", "grupo": "legs"},
    {"nombre": "Sentadilla hack", "rep_min": 8, "rep_max": 12, "incremento_kg": INC_POLEA_MAQUINA,
     "unidad_ingreso": "lb", "mancuernas": 0, "tipo": "compuesto", "grupo": "legs"},
    {"nombre": "Zancadas con mancuernas", "rep_min": 8, "rep_max": 12, "incremento_kg": INC_MANCUERNA,
     "unidad_ingreso": "lb", "mancuernas": 2, "tipo": "compuesto", "grupo": "legs"},
    {"nombre": "Curl femoral sentado", "rep_min": 10, "rep_max": 12, "incremento_kg": INC_POLEA_MAQUINA,
     "unidad_ingreso": "lb", "mancuernas": 0, "tipo": "aislado", "grupo": "legs"},
    {"nombre": "Curl femoral acostado", "rep_min": 10, "rep_max": 12, "incremento_kg": INC_POLEA_MAQUINA,
     "unidad_ingreso": "lb", "mancuernas": 0, "tipo": "aislado", "grupo": "legs"},
    {"nombre": "Aducción de cadera en máquina", "rep_min": 10, "rep_max": 12, "incremento_kg": INC_POLEA_MAQUINA,
     "unidad_ingreso": "lb", "mancuernas": 0, "tipo": "aislado", "grupo": "legs"},
    {"nombre": "Elevación de talones de pie", "rep_min": 10, "rep_max": 12, "incremento_kg": INC_POLEA_MAQUINA,
     "unidad_ingreso": "lb", "mancuernas": 0, "tipo": "aislado", "grupo": "legs"},

    # ===== Core =====
    {"nombre": "Crunch en polea", "rep_min": 10, "rep_max": 12, "incremento_kg": INC_POLEA_MAQUINA,
     "unidad_ingreso": "lb", "mancuernas": 0, "tipo": "aislado", "grupo": "core"},
]


# ---------- Filtro por tipo de día ----------
ORDEN_GRUPOS = ["push", "pull", "legs", "core"]
GRUPOS_POR_DIA = {  # None = todos los ejercicios
    "Upper": {"push", "pull", "core"},
    "Lower": {"legs", "core"},
    "Auxiliares": None,  # lo que no alcanzaste a hacer: cualquier grupo
    "Todos": None,
}


def _sin_tildes(texto: str) -> str:
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()


def filtrar_ejercicios(ejercicios: list[dict], tipo_dia: str) -> list[dict]:
    """Los ejercicios que corresponden a ese tipo de día, ordenados por grupo y nombre."""
    grupos = GRUPOS_POR_DIA[tipo_dia]
    visibles = [e for e in ejercicios if grupos is None or e["grupo"] in grupos]

    def orden(ejercicio):  # sin grupo -> al final
        grupo = ejercicio["grupo"]
        posicion = ORDEN_GRUPOS.index(grupo) if grupo in ORDEN_GRUPOS else len(ORDEN_GRUPOS)
        return posicion, _sin_tildes(ejercicio["nombre"])

    return sorted(visibles, key=orden)


def cargar_configuracion(conexion) -> None:
    """Crea las tablas y carga (o actualiza) el modo y los ejercicios."""
    db.crear_tablas(conexion)
    modo_id = db.guardar_modo(conexion, **MODO_HIPERTROFIA)
    for ejercicio in EJERCICIOS:
        db.guardar_ejercicio(conexion, modo_id=modo_id, **ejercicio)
