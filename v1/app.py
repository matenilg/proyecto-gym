"""Pantalla de la app. Solo dibuja la interfaz: la lógica está en db.py, progresion.py y unidades.py.

Uso en el PC:  .venv\\Scripts\\streamlit.exe run app.py
"""

import datetime
import os
from dataclasses import replace

import pandas as pd  # viene instalado con Streamlit (no es una librería nueva)
import streamlit as st

import db
import respaldo
from calentamiento import descanso_despues, series_calentamiento
from configuracion import GRUPOS_POR_DIA, cargar_configuracion, filtrar_ejercicios
from datos_ejemplo import cargar_datos_ejemplo
from graficos import grafico_linea
from importar_notas import RIR_POR_DEFECTO, importar, interpretar, normalizar
from metricas import hora_local, progreso_1rm, resumen_horario
from nuevo_ejercicio import (EQUIPOS, GRUPOS, armar_ejercicio, equipo_de, normalizar_video, url_propuesta,
                             validar)
from progresion import repeticiones_iniciales, resumen_sesion, sugerir_proxima_sesion
from temporizador import mostrar_temporizador
from unidades import a_kg, desde_kg, formatear_peso

RUTAS = db.rutas_de_bases()  # en el teléfono solo "Real" (en /mnt); en el PC también "Ejemplo"
OPCIONES_RIR = [0, 1, 2, 3, 4]  # 4 significa "4 o más"
ESTILO_ACCION = {  # cómo se muestra cada sugerencia: (función de Streamlit, ícono)
    "subir": (st.success, "⬆️"),
    "mantener": (st.info, "➡️"),
    "bajar": (st.warning, "⬇️"),
    "estancado": (st.warning, "⚠️"),
}

st.set_page_config(page_title="Fornnido", page_icon="🔨", layout="centered")

# Hora del navegador: en el teléfono Python tiene el reloj en UTC (ver metricas.hora_local).
ahora = hora_local(datetime.datetime.now(datetime.timezone.utc), st.context.timezone_offset)
hoy_local = ahora.date()

# ---------- Base de datos ----------
if len(RUTAS) > 1:
    base = st.sidebar.radio("Base de datos", list(RUTAS), help="Ejemplo = datos inventados para probar.")
else:
    base = "Real"
ruta = RUTAS[base]
es_nueva = not os.path.exists(ruta)
conexion = db.conectar(ruta)
if base == "Ejemplo" and es_nueva:
    cargar_datos_ejemplo(conexion)
cargar_configuracion(conexion)  # crea tablas y aplica cambios de configuracion.py


# ---------- Opciones (barra lateral, escondidas) ----------
# Solo cambia cómo se MUESTRAN los pesos. Cada ejercicio sigue ingresándose en su propia unidad.
# Se guarda en la base (tabla ajustes): se mantiene al cerrar la app.
OPCIONES_VISTA = ["Según el ejercicio", "kg", "lb"]
opciones = st.sidebar.expander("⚙️ Opciones")  # más abajo se agrega aquí el salto del ejercicio
with opciones:
    vista_guardada = db.leer_ajuste(conexion, "vista_unidad", OPCIONES_VISTA[0])
    vista_unidad = st.radio(
        "Mostrar pesos en", OPCIONES_VISTA, key=f"{base}_vista_unidad",
        index=OPCIONES_VISTA.index(vista_guardada) if vista_guardada in OPCIONES_VISTA else 0,
        help="«Según el ejercicio» usa la unidad elegida en cada ejercicio. "
             "kg o lb fuerza esa unidad en última vez, sugerencia, series y gráficos.",
    )
    if vista_unidad != vista_guardada:
        db.guardar_ajuste(conexion, "vista_unidad", vista_unidad)

# ---------- Peso corporal (barra lateral, opcional) ----------
# Se registra cuando quieras, con su propia fecha: no es parte de la sesión.
# El 1RM de pull-up y fondos usa el último peso registrado antes de cada sesión.
with st.sidebar:
    st.divider()
    st.subheader("⚖️ Peso corporal (opcional)")
    historial_pc = db.historial_peso_corporal(conexion)
    fecha_pc = st.date_input("Fecha del pesaje", value=hoy_local, format="DD/MM/YYYY", key=f"{base}_fecha_pc")
    fecha_pc_iso = fecha_pc.isoformat()
    peso_del_dia = dict(historial_pc).get(fecha_pc_iso)
    if historial_pc:
        ultima_fecha, ultimo_peso = historial_pc[-1]
        st.caption(f"Último registro: {formatear_peso(ultimo_peso, 'kg')} "
                   f"({ultima_fecha[8:10]}/{ultima_fecha[5:7]}/{ultima_fecha[:4]})")
    peso_pc = st.number_input(
        "Peso corporal (kg)", min_value=20.0, max_value=300.0, step=0.1, format="%.1f",
        value=peso_del_dia if peso_del_dia is not None else (historial_pc[-1][1] if historial_pc else None),
        placeholder="ej. 63,8", key=f"{base}_peso_corporal_{fecha_pc_iso}",
    )
    if st.button(f"Guardar peso del {fecha_pc:%d/%m}", disabled=peso_pc is None, width="stretch"):
        db.guardar_peso_corporal(conexion, fecha_pc_iso, round(peso_pc, 1))
        st.session_state["mensaje"] = "Peso corporal guardado ✅"
        st.rerun()
    if peso_del_dia is not None and st.button(f"Borrar el registro del {fecha_pc:%d/%m}", width="stretch"):
        db.borrar_peso_corporal(conexion, fecha_pc_iso)
        st.rerun()

    if len(historial_pc) >= 2:
        tabla_pc = pd.DataFrame({
            "Fecha": pd.to_datetime([f for f, _ in historial_pc]),
            "Peso corporal (kg)": [p for _, p in historial_pc],
        }).set_index("Fecha")
        st.altair_chart(grafico_linea(tabla_pc, "Peso corporal (kg)", alto=150), width="stretch")
        (fecha_inicio, peso_inicio), (_, peso_actual) = historial_pc[0], historial_pc[-1]
        cambio = f"{peso_actual - peso_inicio:+.1f}".replace(".", ",")
        st.caption(f"{cambio} kg desde el {fecha_inicio[8:10]}/{fecha_inicio[5:7]}/{fecha_inicio[:4]}")

# ---------- Respaldo (barra lateral) ----------
if "mensaje" in st.session_state:  # aviso que viene de antes de un st.rerun()
    st.toast(st.session_state.pop("mensaje"))

with st.sidebar:
    st.divider()
    st.subheader("Respaldo")
    st.download_button(
        "⬇️ Descargar respaldo", data=respaldo.exportar(ruta),
        file_name=respaldo.nombre_archivo(hoy_local.isoformat()),
        mime="application/octet-stream", width="stretch",
        help="Guarda una copia de esta base. Hazlo seguido: en el teléfono los datos viven solo en el navegador.",
    )
    # Sin filtro de extensión: en Android el selector a veces no reconoce .db. Se valida el contenido.
    numero_subida = st.session_state.get("restauraciones", 0)
    archivo = st.file_uploader("Restaurar desde un respaldo", key=f"subida_{numero_subida}")
    if archivo is not None:
        datos = archivo.getvalue()
        if not respaldo.es_respaldo_valido(datos):
            st.error("Ese archivo no es un respaldo de esta app.")
        else:
            confirmar = st.checkbox(f"Entiendo que reemplaza los datos actuales de la base {base}")
            if st.button("Restaurar", disabled=not confirmar, width="stretch"):
                conexion.close()  # la base debe estar cerrada antes de reemplazarla
                respaldo.restaurar(ruta, datos)
                st.session_state["restauraciones"] = numero_subida + 1  # limpia el selector
                st.session_state["mensaje"] = "Respaldo restaurado ✅"
                st.rerun()

# ---------- Fecha y ejercicio ----------
st.title("Registrar")
if base == "Ejemplo":
    st.caption("⚠️ Estás en la base de EJEMPLO.")

fecha = st.date_input("Fecha", value=hoy_local, format="DD/MM/YYYY")
fecha_iso = fecha.isoformat()
ejercicios = {e["id"]: e for e in db.listar_ejercicios(conexion)}
# Solo filtra la lista (no se guarda). Upper = push + pull + core; Lower = legs + core.
tipo_dia = st.segmented_control(
    "Día", list(GRUPOS_POR_DIA), default="Todos", required=True, key=f"{base}_tipo_dia",
)
visibles = filtrar_ejercicios(list(ejercicios.values()), tipo_dia)
# Un solo buscador, que ignora tildes («nordico» encuentra «nórdico»). live: filtra mientras escribes
# (tras una pausa corta), sin tener que apretar Enter. El selector de abajo no deja escribir (filter_mode=None).
buscado = normalizar(st.text_input("🔎 Buscar ejercicio", key=f"{base}_buscar", placeholder="ej. curl nordico",
                                   type="search", live="400ms"))
if buscado:
    visibles = [e for e in visibles if buscado in normalizar(e["nombre"])]
    if not visibles:
        st.info("Ningún ejercicio coincide con la búsqueda (ni con el filtro del día).")
        st.stop()
# Abre en el último ejercicio que usaste (se guarda en la base, como «Mostrar pesos en»).
ids_visibles = [e["id"] for e in visibles]
clave_selector = f"{base}_ejercicio"
ultimo = db.leer_ajuste(conexion, "ultimo_ejercicio", "")
if clave_selector not in st.session_state and ultimo.isdigit() and int(ultimo) in ids_visibles:
    st.session_state[clave_selector] = int(ultimo)  # solo al abrir; después manda lo que elijas
if st.session_state.get(clave_selector) not in ids_visibles:
    st.session_state.pop(clave_selector, None)  # el filtro del día lo escondió: parte en el primero
ejercicio_id = st.selectbox(
    "Ejercicio", ids_visibles, key=clave_selector, filter_mode=None,  # se busca arriba, con 🔎
    format_func=lambda i: ("🆕 " if ejercicios[i]["provisional"] else "") + ejercicios[i]["nombre"],
)
if str(ejercicio_id) != ultimo:
    db.guardar_ajuste(conexion, "ultimo_ejercicio", str(ejercicio_id))
ejercicio = ejercicios[ejercicio_id]
if ejercicio["provisional"]:
    st.caption("🆕 Provisional: lo agregaste a mano y falta aceptarlo (ver ⚙️ Opciones → Agregar ejercicio).")

unidad = st.segmented_control(
    "Unidad", ["kg", "lb"], default=ejercicio["unidad_ingreso"],
    required=True, key=f"{base}_unidad_{ejercicio_id}",
)
if unidad != ejercicio["unidad_ingreso"]:
    db.cambiar_unidad(conexion, ejercicio_id, unidad)  # se recuerda para la próxima vez
unidad_vista = unidad if vista_unidad == "Según el ejercicio" else vista_unidad  # solo para mostrar
if unidad_vista != unidad:
    st.caption(f"Mostrando pesos en {unidad_vista} (⚙️ Opciones). Este ejercicio se ingresa en {unidad}.")

# ---------- Salto del ejercicio (escondido en ⚙️ Opciones) ----------
# Lo ajustado aquí tiene prioridad sobre configuracion.py (columna incremento_propio).
with opciones:
    st.divider()
    st.markdown(f"**Salto de {ejercicio['nombre']}**")
    st.caption("Cuánto sube el peso cuando la sugerencia es «subir».")
    salto = st.number_input(
        f"Salto ({unidad})", min_value=0.1, value=float(desde_kg(ejercicio["incremento_kg"], unidad)),
        step=0.5, format="%g", key=f"{base}_salto_{ejercicio_id}_{unidad}",
    )
    ajustado = ejercicio["incremento_propio"] is not None
    st.caption(f"Según configuracion.py: {formatear_peso(ejercicio['incremento_config'], unidad)}"
               + (" · ahora usa el ajustado aquí" if ajustado else ""))
    if st.button("Guardar salto", key=f"{base}_guardar_salto", width="stretch",
                 disabled=abs(a_kg(salto, unidad) - ejercicio["incremento_kg"]) < 1e-6):
        db.cambiar_incremento(conexion, ejercicio_id, a_kg(salto, unidad))
        st.session_state["mensaje"] = f"Salto de {ejercicio['nombre']}: {formatear_peso(a_kg(salto, unidad), unidad)} ✅"
        st.rerun()
    if ajustado and st.button("Volver al de configuracion.py", key=f"{base}_volver_salto", width="stretch"):
        db.cambiar_incremento(conexion, ejercicio_id, None)
        st.rerun()

    # Modo del ejercicio (Fase 3): hipertrofia o fuerza. Lo elegido aquí manda sobre configuracion.py.
    st.markdown(f"**Modo de {ejercicio['nombre']}**")
    modos = db.listar_modos(conexion)
    modo_elegido = st.segmented_control(
        "Modo", modos, default=ejercicio["modo"], required=True, label_visibility="collapsed",
        format_func=str.capitalize, key=f"{base}_modo_{ejercicio_id}",
    )
    st.caption("Fuerza: menos reps (rango del modo) con más peso y más descanso. "
               "Al cambiar, la próxima sugerencia usa el rango nuevo.")
    if modo_elegido != ejercicio["modo"]:
        db.cambiar_modo(conexion, ejercicio_id, modo_elegido)
        st.session_state["mensaje"] = f"{ejercicio['nombre']}: modo {modo_elegido} ✅"
        st.rerun()


def series_de_hoy():
    sesion_id = db.buscar_sesion(conexion, fecha_iso)
    return db.series_de_sesion(conexion, sesion_id, ejercicio_id) if sesion_id else []


# ---------- Última vez y sugerencia (con sesiones ANTERIORES a esta fecha) ----------
anterior = db.ultima_sesion(conexion, ejercicio_id, antes_de=fecha_iso)
historial = db.historial_de_ejercicio(conexion, ejercicio_id, antes_de=fecha_iso)
sugerencia = None
if historial:
    sugerencia = sugerir_proxima_sesion(  # el motivo se escribe en la unidad que se muestra
        historial, replace(db.config_de_ejercicio(conexion, ejercicio_id), unidad=unidad_vista))

if anterior:
    fecha_anterior, series_anteriores = anterior
    dia, mes = fecha_anterior[8:10], fecha_anterior[5:7]
    st.markdown(f"**Última vez ({dia}/{mes}):** {resumen_sesion(series_anteriores, unidad_vista)}")
if sugerencia:
    mostrar, icono = ESTILO_ACCION[sugerencia.accion]
    mostrar(
        f"{icono} **{sugerencia.accion.capitalize()}: {formatear_peso(sugerencia.peso_kg, unidad_vista)}**"
        f"  \n{sugerencia.motivo}"
    )
else:
    st.info("Primera vez con este ejercicio: registra tus series y desde la próxima sesión habrá sugerencia.")

parametros = db.parametros_del_modo(conexion, ejercicio_id)
st.caption(  # una línea; la fuente queda en el ícono de ayuda (?) para no empujar el formulario
    f"Modo {parametros['modo']} · rango {ejercicio['rep_min']}–{ejercicio['rep_max']} · "
    f"descanso {parametros['descanso']}",
    help=f"Ejercicio {parametros['tipo']}. Fuente: {parametros['fuente']}",
)
if ejercicio["video"]:  # se abre en otra pestaña (en el teléfono, en la app de YouTube)
    st.link_button("▶️ Ver técnica", ejercicio["video"], width="stretch")

# ---------- Formulario ----------
# Las keys incluyen la base: así los valores de 'Real' y 'Ejemplo' no se mezclan.
# Valores iniciales: si ya hay series hoy, la última de hoy; si no, el peso sugerido.
hoy = series_de_hoy()
ultima = db.ultima_serie(conexion, ejercicio_id)
if hoy:
    peso_inicial_kg = hoy[-1][1].peso_kg
elif sugerencia:
    peso_inicial_kg = sugerencia.peso_kg
else:
    peso_inicial_kg = ultima.peso_kg if ultima else 0.0
reps_iniciales = repeticiones_iniciales(  # regla en progresion.py (probada)
    [serie for _, serie in hoy], anterior[1] if anterior else None,
    sugerencia.accion if sugerencia else None, ejercicio["rep_min"],
)
rir_inicial = ultima.rir if ultima else 2

# Calentamiento sugerido (Fase 3): antes de la primera serie de hoy, hacia el peso de trabajo.
# Cada serie es un botón: al tocarlo queda ✅ y parte el descanso (corto entre ellas).
if not hoy:
    calentamiento = series_calentamiento(peso_inicial_kg, ejercicio["incremento_kg"], ejercicio["rep_min"],
                                         equipo_de(ejercicio), ejercicio["tipo"])
    if calentamiento:
        st.caption("🔥 Calentamiento: toca cada serie al terminarla para descansar",
                   help="Series de aproximación antes de la primera serie (no se registran). "
                        "Fuente: Ribeiro 2020 (2 series al 40 % y 80 % del peso de trabajo). Ver documentacion/FUENTES.md. "
                        "Descanso: 1 min entre ellas y 1,5 min antes de la serie de trabajo (convención).")
        hechas = st.session_state.setdefault("calentamiento_hecho", set())
        columnas = st.columns(len(calentamiento))
        for indice, ((peso_kg, reps), columna) in enumerate(zip(calentamiento, columnas)):
            marca = (base, fecha_iso, ejercicio_id, indice)
            texto = (f"sin lastre × {reps}" if ejercicio["suma_peso_corporal"]
                     else f"{formatear_peso(peso_kg, unidad_vista)} × {reps}")
            with columna:
                if st.button(("✅ " if marca in hechas else "") + texto, width="stretch",
                             key=f"{base}_calentamiento_{ejercicio_id}_{indice}"):
                    hechas.add(marca)
                    st.session_state["descanso"] = {
                        "token": f"cal-{ejercicio_id}-{indice}-{datetime.datetime.now().timestamp()}",
                        "segundos": descanso_despues(indice, len(calentamiento))}
                    st.rerun()

col_peso, col_reps = st.columns(2)
with col_peso:
    peso = st.number_input(
        f"Peso ({unidad})", min_value=0.0, value=float(desde_kg(peso_inicial_kg, unidad)),
        step=desde_kg(ejercicio["incremento_kg"], unidad), format="%g",
        key=f"{base}_peso_{ejercicio_id}_{unidad}",
    )
with col_reps:
    repeticiones = st.number_input(
        "Repeticiones", min_value=1, max_value=50, value=reps_iniciales, step=1,
        key=f"{base}_reps_{ejercicio_id}",
    )
rir = st.segmented_control(
    "RIR (repeticiones en reserva)", OPCIONES_RIR, default=rir_inicial, required=True,
    format_func=lambda x: "4+" if x == 4 else str(x), key=f"{base}_rir_{ejercicio_id}",
)

if st.button("Guardar serie", type="primary", width="stretch"):
    sesion_id = db.sesion_de_fecha(conexion, fecha_iso)
    # La hora solo tiene sentido si la serie es de hoy (no al completar un día pasado).
    hora = ahora.strftime("%H:%M") if fecha == hoy_local else None
    db.registrar_serie(conexion, sesion_id, ejercicio_id, a_kg(peso, unidad), repeticiones, rir, hora=hora)
    st.toast("Serie guardada ✅")
    # Temporizador (Fase 3): parte solo; token nuevo = cuenta nueva. Sigue visible al cambiar de ejercicio.
    st.session_state["descanso"] = {"token": f"{ejercicio_id}-{datetime.datetime.now().timestamp()}",
                                    "segundos": parametros["descanso_seg"]}
if "descanso" in st.session_state:
    mostrar_temporizador(**st.session_state["descanso"])

# ---------- Series de hoy ----------
st.subheader(f"{fecha:%d/%m} · {ejercicio['nombre']}")
horario = resumen_horario(db.horas_de_fecha(conexion, fecha_iso))  # todos los ejercicios del día
if horario:
    st.caption(f"⏱️ Sesión: {horario} (de la primera a la última serie)")
hoy = series_de_hoy()  # se vuelve a leer: puede haber una serie recién guardada

if not hoy:
    st.write("Aún no hay series de este ejercicio en esta fecha.")
else:
    for numero, (_, serie) in enumerate(hoy, start=1):
        rir_texto = "4+" if serie.rir >= 4 else serie.rir
        st.write(f"{numero}. {formatear_peso(serie.peso_kg, unidad_vista)} × {serie.repeticiones} · RIR {rir_texto}")
    if st.button("Borrar última serie", width="stretch"):
        ultima_id, _ = hoy[-1]
        db.borrar_serie(conexion, ultima_id)
        st.rerun()

# ---------- Progreso (gráfico) ----------
# Dos gráficos separados (no uno con dos ejes): peso y repeticiones tienen escalas distintas.
with st.expander("📈 Progreso", expanded=False):
    progreso = db.progreso_de_ejercicio(conexion, ejercicio_id)
    if len(progreso) < 2:
        st.write("Se necesitan al menos 2 sesiones para ver una tendencia.")
    else:
        columna_peso = f"Peso ({unidad_vista})"
        tabla = pd.DataFrame({
            "Fecha": pd.to_datetime([fila["fecha"] for fila in progreso]),
            columna_peso: [desde_kg(fila["peso_kg"], unidad_vista) for fila in progreso],
            "Repeticiones totales": [fila["reps_total"] for fila in progreso],
        }).set_index("Fecha")
        st.markdown(f"**{columna_peso}**")
        st.altair_chart(grafico_linea(tabla, columna_peso), width="stretch")
        st.markdown("**Repeticiones totales por sesión**")
        st.altair_chart(grafico_linea(tabla, "Repeticiones totales", decimales=0), width="stretch")

        # 1RM estimado (Epley, ajustado por RIR). Tercer gráfico, misma escala que el peso.
        historial_pc = db.historial_peso_corporal(conexion)
        puntos_1rm = progreso_1rm(db.sesiones_de_ejercicio(conexion, ejercicio_id), ejercicio, historial_pc)
        columna_1rm = f"1RM estimado ({unidad_vista})"
        if puntos_1rm:
            tabla[columna_1rm] = [desde_kg(p["e1rm_kg"], unidad_vista) for p in puntos_1rm]
            st.markdown(f"**{columna_1rm}**")
            st.altair_chart(grafico_linea(tabla, columna_1rm), width="stretch")
            detalle = "peso corporal + lastre" if ejercicio["suma_peso_corporal"] else (
                "peso de las 2 mancuernas" if ejercicio["mancuernas"] == 2 else "peso registrado")
            st.caption(
                f"Fórmula de Epley con la mejor serie de cada sesión, usando reps + RIR y {detalle}. "
                "Es una estimación (poco precisa sobre ~10 reps): sirve para ver la tendencia."
            )
        elif ejercicio["suma_peso_corporal"]:
            st.info("Registra tu peso corporal (barra lateral, cuando quieras) para ver el 1RM estimado de este ejercicio.")

        if st.toggle("Ver como tabla", key=f"{base}_tabla_{ejercicio_id}"):
            st.dataframe(tabla, width="stretch")

# ---------- Importar desde notas ----------
with st.expander("📋 Importar desde notas", expanded=False):
    st.caption(
        "Pega el texto de tu nota. Formato: una línea con la fecha (22/12) y debajo "
        "`Ejercicio peso x reps`, separadas por coma. RIR opcional con @ (60x10@1); "
        f"si no está, se asume {RIR_POR_DEFECTO}. `x3` al final repite la serie 3 veces."
    )
    numero_importacion = st.session_state.get("importaciones", 0)
    texto = st.text_area("Texto de la nota", height=150, key=f"{base}_notas_{numero_importacion}",
                         placeholder="22/12\nBanca 60x10, 60x9, 60x8@1\nRemo 60x10x3")
    if texto.strip():
        registros, errores = interpretar(texto, list(ejercicios.values()), hoy_local)
        for error in errores:
            st.error(f"Línea {error.numero_linea}: «{error.texto.strip()}» — {error.mensaje}")
        if registros:
            unidades_por_id = {e["id"]: e["unidad_ingreso"] for e in ejercicios.values()}
            st.dataframe(
                [{
                    "Fecha": f"{r.fecha[8:10]}/{r.fecha[5:7]}/{r.fecha[:4]}",
                    "Ejercicio": r.nombre,
                    "Series": resumen_sesion(r.series, unidades_por_id[r.ejercicio_id])
                              + (f" (RIR {RIR_POR_DEFECTO} asumido)" if r.rir_asumido else ""),
                } for r in registros],
                hide_index=True, width="stretch",
            )
        if errores:
            st.warning("Corrige las líneas con error para poder importar.")
        elif registros and st.button(f"Importar {len(registros)} ejercicio(s)", type="primary", width="stretch"):
            importados, omitidos = importar(conexion, registros)
            mensaje = f"Importados: {importados} ✅"
            if omitidos:
                mensaje += f" · Omitidos (ya estaban ese día): {omitidos}"
            st.session_state["mensaje"] = mensaje
            st.session_state["importaciones"] = numero_importacion + 1  # limpia el cuadro de texto
            st.rerun()

# ---------- Agregar ejercicio a mano (provisional + propuesta), escondido en ⚙️ Opciones ----------
# La base grande ya está entera en el selector: esto es solo para uno que no esté en ninguna lista.
# "Proponer" abre un issue de GitHub para pasarlo a configuracion.py.
with opciones:
    st.divider()
    st.markdown("**➕ Agregar ejercicio a mano**")
    st.caption(f"Ya tienes {len(ejercicios)} en la lista. Úsalo solo si el tuyo no aparece.")
    modo_id = db.id_del_modo(conexion, "hipertrofia")  # los nuevos parten en hipertrofia (como los demás)
    rango_modo = db.rango_del_modo(conexion, modo_id)
    with st.form(f"{base}_nuevo_ejercicio", clear_on_submit=False, border=False):
        nombre_nuevo = st.text_input("Nombre", placeholder="ej. Remo Meadows")
        grupo_nuevo = st.selectbox("Grupo", list(GRUPOS), format_func=GRUPOS.get)
        tipo_nuevo = st.selectbox("Tipo", ["compuesto", "aislado"],
                                  help="Compuesto: varias articulaciones (más descanso).")
        equipo_nuevo = st.selectbox(
            "Equipo", list(EQUIPOS),
            format_func=lambda e: f"{e} (saltos de {formatear_peso(EQUIPOS[e]['incremento_kg'], EQUIPOS[e]['unidad_ingreso'])})",
        )
        mancuernas_nuevo = st.segmented_control(
            "Mancuernas (solo si el equipo es Mancuernas)", [1, 2], default=2, required=True,
            format_func=lambda n: "Una (unilateral)" if n == 1 else "Dos",
        )
        col_min, col_max = st.columns(2)
        with col_min:
            rep_min_nuevo = st.number_input("Reps mínimo", min_value=rango_modo[0], max_value=rango_modo[1], value=8)
        with col_max:
            rep_max_nuevo = st.number_input("Reps máximo", min_value=rango_modo[0], max_value=rango_modo[1], value=12)
        video_nuevo = st.text_input("Video de YouTube (opcional)", placeholder="Pega el link de Compartir")
        agregar = st.form_submit_button("Agregar", type="primary", width="stretch")

    if agregar:
        nuevo = armar_ejercicio(nombre_nuevo, grupo_nuevo, tipo_nuevo, equipo_nuevo, mancuernas_nuevo,
                                rep_min_nuevo, rep_max_nuevo)
        errores = validar(nuevo, [e["nombre"] for e in ejercicios.values()], rango_modo)
        try:
            video = normalizar_video(video_nuevo)
        except ValueError as error:
            errores.append(str(error))
        for error in errores:
            st.error(error)
        if not errores:
            db.guardar_ejercicio(conexion, modo_id=modo_id, video=video, provisional=True, **nuevo)
            st.session_state["mensaje"] = f"«{nuevo['nombre']}» agregado ✅ Ya puedes registrarlo."
            st.rerun()

    provisionales = [e for e in ejercicios.values() if e["provisional"]]
    if provisionales:
        st.markdown("**Provisionales** (falta aceptarlos)")
        st.caption("«Proponer» abre GitHub con todo escrito: solo toca «Create». "
                   "Luego, en una sesión con Claude, se acepta o se rechaza.")
    for provisional in provisionales:
        st.write(f"🆕 {provisional['nombre']}")
        datos = {k: provisional[k] for k in ("nombre", "rep_min", "rep_max", "incremento_kg",
                                             "unidad_ingreso", "mancuernas", "tipo", "grupo")}
        if provisional["suma_peso_corporal"]:
            datos["suma_peso_corporal"] = True
        col_proponer, col_borrar = st.columns(2)
        with col_proponer:
            st.link_button("📨 Proponer", url_propuesta(datos, provisional["video"]), width="stretch")
        with col_borrar:
            confirmar = st.checkbox("Borrar también sus series", key=f"{base}_confirmar_{provisional['id']}")
            if st.button("🗑️ Borrar", key=f"{base}_borrar_{provisional['id']}", disabled=not confirmar,
                         width="stretch"):
                db.borrar_ejercicio_provisional(conexion, provisional["id"])
                st.session_state["mensaje"] = f"«{provisional['nombre']}» borrado"
                st.rerun()

conexion.close()
