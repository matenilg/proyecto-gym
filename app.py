"""Pantalla de la app. Solo dibuja la interfaz: la lógica está en db.py, progresion.py y unidades.py.

Uso en el PC:  .venv\\Scripts\\streamlit.exe run app.py
"""

import datetime
import os

import streamlit as st

import db
from configuracion import cargar_configuracion
from datos_ejemplo import RUTA_EJEMPLO, cargar_datos_ejemplo
from unidades import a_kg, desde_kg, formatear_peso

RUTAS = {"Real": "gym.db", "Ejemplo": RUTA_EJEMPLO}
OPCIONES_RIR = [0, 1, 2, 3, 4]  # 4 significa "4 o más"

st.set_page_config(page_title="Gym", page_icon="🏋️", layout="centered")

# ---------- Base de datos ----------
base = st.sidebar.radio("Base de datos", list(RUTAS), help="Ejemplo = datos inventados para probar.")
ruta = RUTAS[base]
es_nueva = not os.path.exists(ruta)
conexion = db.conectar(ruta)
if base == "Ejemplo" and es_nueva:
    cargar_datos_ejemplo(conexion)
cargar_configuracion(conexion)  # crea tablas y aplica cambios de configuracion.py

# ---------- Formulario ----------
st.title("Registrar")
if base == "Ejemplo":
    st.caption("⚠️ Estás en la base de EJEMPLO.")

fecha = st.date_input("Fecha", value="today", format="DD/MM/YYYY")
ejercicios = {e["id"]: e for e in db.listar_ejercicios(conexion)}
ejercicio_id = st.selectbox(
    "Ejercicio", list(ejercicios), format_func=lambda i: ejercicios[i]["nombre"]
)
ejercicio = ejercicios[ejercicio_id]

unidad = st.segmented_control(
    "Unidad", ["kg", "lb"], default=ejercicio["unidad_ingreso"],
    required=True, key=f"unidad_{ejercicio_id}",
)
if unidad != ejercicio["unidad_ingreso"]:
    db.cambiar_unidad(conexion, ejercicio_id, unidad)  # se recuerda para la próxima vez

# Valores iniciales: los de la última serie de este ejercicio.
ultima = db.ultima_serie(conexion, ejercicio_id)
peso_inicial = desde_kg(ultima.peso_kg, unidad) if ultima else 0.0
reps_iniciales = ultima.repeticiones if ultima else ejercicio["rep_min"]
rir_inicial = ultima.rir if ultima else 2

col_peso, col_reps = st.columns(2)
with col_peso:
    peso = st.number_input(
        f"Peso ({unidad})", min_value=0.0, value=float(peso_inicial),
        step=desde_kg(ejercicio["incremento_kg"], unidad), format="%g",
        key=f"peso_{ejercicio_id}_{unidad}",
    )
with col_reps:
    repeticiones = st.number_input(
        "Repeticiones", min_value=1, max_value=50, value=reps_iniciales, step=1,
        key=f"reps_{ejercicio_id}",
    )
rir = st.segmented_control(
    "RIR (repeticiones en reserva)", OPCIONES_RIR, default=rir_inicial, required=True,
    format_func=lambda x: "4+" if x == 4 else str(x), key=f"rir_{ejercicio_id}",
)

if st.button("Guardar serie", type="primary", width="stretch"):
    sesion_id = db.sesion_de_fecha(conexion, fecha.isoformat())
    db.registrar_serie(conexion, sesion_id, ejercicio_id, a_kg(peso, unidad), repeticiones, rir)
    st.toast("Serie guardada ✅")

# ---------- Series de hoy ----------
st.subheader(f"{fecha:%d/%m} · {ejercicio['nombre']}")
sesion_id = db.buscar_sesion(conexion, fecha.isoformat())
series = db.series_de_sesion(conexion, sesion_id, ejercicio_id) if sesion_id else []

if not series:
    st.write("Aún no hay series de este ejercicio en esta fecha.")
else:
    for numero, (_, serie) in enumerate(series, start=1):
        rir_texto = "4+" if serie.rir >= 4 else serie.rir
        st.write(f"{numero}. {formatear_peso(serie.peso_kg, unidad)} × {serie.repeticiones} · RIR {rir_texto}")
    if st.button("Borrar última serie", width="stretch"):
        ultima_id, _ = series[-1]
        db.borrar_serie(conexion, ultima_id)
        st.rerun()

conexion.close()
