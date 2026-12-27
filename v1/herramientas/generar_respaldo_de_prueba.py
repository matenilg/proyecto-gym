"""Crea un respaldo .db con el código de la v1, para probar que la v2 lo abre (datos inventados).

Lo usan las pruebas en navegador de la v2 (v2/e2e/). Solo hay que ejecutarlo de nuevo si cambia el esquema.

Uso (desde v1/):  ..\\.venv\\Scripts\\python.exe herramientas\\generar_respaldo_de_prueba.py
"""

import sys
from pathlib import Path

V1 = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(V1))

import db  # noqa: E402
from configuracion import cargar_configuracion  # noqa: E402

DESTINO = V1.parent / "v2" / "e2e" / "datos" / "respaldo_v1.db"

# Datos INVENTADOS: 2 sesiones de banca (5 series) y un peso corporal.
SESIONES = {
    "2026-12-22": [(60, 12, 2), (60, 11, 2), (60, 10, 1)],
    "2026-12-26": [(65, 8, 2), (65, 7, 1)],
}

if __name__ == "__main__":
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    DESTINO.unlink(missing_ok=True)
    conexion = db.conectar(str(DESTINO))
    cargar_configuracion(conexion)
    banca = db.id_de_ejercicio(conexion, "Press de banca")
    for fecha, series in SESIONES.items():
        sesion = db.sesion_de_fecha(conexion, fecha)
        for peso, reps, rir in series:
            db.registrar_serie(conexion, sesion, banca, peso, reps, rir)
    db.guardar_peso_corporal(conexion, "2026-12-20", 64.2)
    conexion.close()
    print(f"Listo: {DESTINO.relative_to(V1.parent)}")
