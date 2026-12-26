"""Configuración REAL: el modo hipertrofia y mis ejercicios.

Este archivo es la fuente de verdad. Si algo cambia (ej. otro gym, otros incrementos),
se edita aquí y se vuelve a ejecutar cargar_configuracion: actualiza sin duplicar.
"""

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

# mancuernas: 0 = barra, polea, máquina o peso corporal; 2 = dos mancuernas.
# Pull-up: se registra solo el lastre.
EJERCICIOS = [
    {"nombre": "Press de banca", "rep_min": 6, "rep_max": 10, "incremento_kg": 5.0,
     "unidad_ingreso": "kg", "mancuernas": 0, "tipo": "compuesto"},
    {"nombre": "Pull over", "rep_min": 10, "rep_max": 12, "incremento_kg": lb_a_kg(10),
     "unidad_ingreso": "lb", "mancuernas": 0, "tipo": "aislado"},
    {"nombre": "Remo", "rep_min": 6, "rep_max": 10, "incremento_kg": 5.0,
     "unidad_ingreso": "kg", "mancuernas": 0, "tipo": "compuesto"},
    {"nombre": "Pull-up", "rep_min": 6, "rep_max": 10, "incremento_kg": 2.5,
     "unidad_ingreso": "kg", "mancuernas": 0, "tipo": "compuesto"},
    {"nombre": "Elevaciones laterales", "rep_min": 10, "rep_max": 12, "incremento_kg": lb_a_kg(10),
     "unidad_ingreso": "lb", "mancuernas": 0, "tipo": "aislado"},
    {"nombre": "Curl bayesiano", "rep_min": 10, "rep_max": 12, "incremento_kg": lb_a_kg(10),
     "unidad_ingreso": "lb", "mancuernas": 0, "tipo": "aislado"},
    {"nombre": "Sentadilla búlgara", "rep_min": 10, "rep_max": 12, "incremento_kg": lb_a_kg(5),
     "unidad_ingreso": "lb", "mancuernas": 2, "tipo": "compuesto"},
    {"nombre": "Extensión de cuádriceps", "rep_min": 10, "rep_max": 12, "incremento_kg": lb_a_kg(10),
     "unidad_ingreso": "lb", "mancuernas": 0, "tipo": "aislado"},
]


def cargar_configuracion(conexion) -> None:
    """Crea las tablas y carga (o actualiza) el modo y los ejercicios."""
    db.crear_tablas(conexion)
    modo_id = db.guardar_modo(conexion, **MODO_HIPERTROFIA)
    for ejercicio in EJERCICIOS:
        db.guardar_ejercicio(conexion, modo_id=modo_id, **ejercicio)
