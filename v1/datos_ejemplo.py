"""Datos INVENTADOS para probar la app. Nunca se mezclan con los datos reales.

Se guardan en ejemplo.db (aparte de la base real). Cada ejercicio tiene un
escenario pensado para mostrar un caso distinto de la regla de progresión.

Uso:  .venv\\Scripts\\python.exe datos_ejemplo.py
"""

import os

import db
from configuracion import cargar_configuracion
from progresion import sugerir_proxima_sesion
from unidades import lb_a_kg

RUTA_EJEMPLO = "ejemplo.db"

# 3 semanas antes de las fiestas. Upper: lunes y jueves. Lower: martes y viernes.
FECHAS_UPPER = ["2026-11-30", "2026-12-03", "2026-12-07", "2026-12-10", "2026-12-14", "2026-12-17"]
FECHAS_LOWER = ["2026-12-01", "2026-12-04", "2026-12-08", "2026-12-11", "2026-12-15", "2026-12-18"]

# Escenario por ejercicio: (días, lista de sesiones). Cada sesión: (peso_kg, [reps], rir).
# Cada escenario ocupa las últimas fechas de su tipo de día.
ESCENARIOS = {
    # Sube de peso: llega a 10/10/10 con RIR 2.
    "Press de banca": (FECHAS_UPPER, [
        (60, [8, 7, 6], 2), (60, [9, 8, 7], 2), (60, [10, 9, 8], 2),
        (60, [10, 10, 9], 2), (60, [10, 10, 10], 2),
    ]),
    # Estancado: 5 sesiones iguales (4 sin mejorar a la anterior).
    "Remo": (FECHAS_UPPER, [(60, [9, 8, 7], 1)] * 5),
    # Bajo el mínimo dos veces después de subir: vuelve al peso anterior.
    "Pull-up": (FECHAS_UPPER, [
        (5, [8, 7, 7], 2), (5, [9, 8, 8], 2), (5, [10, 10, 10], 2),
        (7.5, [5, 5, 4], 1), (7.5, [5, 4, 4], 1),
    ]),
    # Tope del rango pero al fallo (RIR 0): mantiene.
    "Elevaciones laterales": (FECHAS_UPPER, [
        (lb_a_kg(15), [10, 10, 10], 2), (lb_a_kg(15), [11, 11, 10], 1),
        (lb_a_kg(15), [12, 12, 12], 0),
    ]),
    # Dentro del rango: mantiene y suma repeticiones.
    "Pull over": (FECHAS_UPPER, [
        (lb_a_kg(40), [10, 10, 10], 2), (lb_a_kg(40), [11, 10, 10], 2),
        (lb_a_kg(40), [12, 11, 10], 2),
    ]),
    # Bajo el mínimo una vez recién subido: mantiene una sesión más.
    "Curl bayesiano": (FECHAS_UPPER, [
        (lb_a_kg(20), [12, 12, 12], 2), (lb_a_kg(30), [9, 8, 8], 1),
    ]),
    # Sube de peso (mancuernas en lb).
    "Sentadilla búlgara": (FECHAS_LOWER, [
        (lb_a_kg(25), [10, 10, 10], 3), (lb_a_kg(25), [11, 11, 10], 2),
        (lb_a_kg(25), [12, 12, 12], 2),
    ]),
    # Ejercicio nuevo: una sola sesión.
    "Extensión de cuádriceps": (FECHAS_LOWER, [(lb_a_kg(100), [11, 10, 10], 2)]),
}


# Peso corporal inventado (para el 1RM de Pull-up, que suma peso corporal + lastre).
PESOS_CORPORALES = [("2026-11-30", 63.8), ("2026-12-07", 64.0), ("2026-12-14", 64.1)]


def cargar_datos_ejemplo(conexion) -> None:
    cargar_configuracion(conexion)
    for fecha, peso in PESOS_CORPORALES:
        db.guardar_peso_corporal(conexion, fecha, peso)
    sesiones_por_fecha = {}  # una sesión por día, compartida por los ejercicios de ese día

    for nombre, (fechas, sesiones) in ESCENARIOS.items():
        ejercicio_id = db.id_de_ejercicio(conexion, nombre)
        fechas_usadas = fechas[-len(sesiones):]
        for fecha, (peso_kg, repeticiones, rir) in zip(fechas_usadas, sesiones):
            if fecha not in sesiones_por_fecha:
                sesiones_por_fecha[fecha] = db.crear_sesion(conexion, fecha)
            for reps in repeticiones:
                db.registrar_serie(conexion, sesiones_por_fecha[fecha], ejercicio_id,
                                   peso_kg, reps, rir)


if __name__ == "__main__":
    if os.path.exists(RUTA_EJEMPLO):
        os.remove(RUTA_EJEMPLO)  # se regenera desde cero cada vez
    conexion = db.conectar(RUTA_EJEMPLO)
    cargar_datos_ejemplo(conexion)

    print(f"Creado {RUTA_EJEMPLO}. Sugerencias:\n")
    for nombre in ESCENARIOS:
        ejercicio_id = db.id_de_ejercicio(conexion, nombre)
        sugerencia = sugerir_proxima_sesion(
            db.historial_de_ejercicio(conexion, ejercicio_id),
            db.config_de_ejercicio(conexion, ejercicio_id),
        )
        print(f"- {nombre}: [{sugerencia.accion}] {sugerencia.motivo}")
    conexion.close()
