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
    # Temporizador (decisión del usuario, 27-12-2026): 3 min en compuestos y 2 en aislados,
    # el máximo de cada rango. Se ajusta con ±30 s en la pantalla.
    "descanso_compuesto_seg": 180,
    "descanso_aislado_seg": 120,
    # Detalle y links en documentacion/FUENTES.md (revisado por el usuario el 26-12-2026).
    "fuente": (
        "Rango: convención; la hipertrofia es similar en muchos rangos si se entrena cerca "
        "del fallo (Schoenfeld 2017). RIR: escala de Zourdos 2016; el fallo no es superior "
        "(Refalo 2023). Descanso: 3 min favorece en compuestos (Schoenfeld 2016); "
        "en aislados, convención."
    ),
}

# Fase 3. Se elige por ejercicio en la app (⚙️ Opciones). Detalle y links en documentacion/FUENTES.md
# (PENDIENTE de revisión del usuario, igual que se hizo con hipertrofia).
MODO_FUERZA = {
    "nombre": "fuerza",
    "rep_min": 3,
    "rep_max": 6,
    "rir_min": 1,
    "rir_max": 3,
    "descanso_compuesto": "3 a 5 min",
    "descanso_aislado": "2 a 3 min",
    "descanso_compuesto_seg": 180,
    "descanso_aislado_seg": 120,
    "fuente": (
        "Rango: cargas altas (>60 % 1RM) dan más fuerza máxima que las livianas (Schoenfeld 2017); "
        "3–6 reps es convención. RIR: entrenar más cerca del fallo casi no cambia la fuerza "
        "(Robinson 2024), así que no hace falta llegar al fallo. Descanso: 3–5 min en compuestos "
        "(de Salles 2009); la evidencia reciente es menos clara. En aislados, convención."
    ),
}

MODOS = [MODO_HIPERTROFIA, MODO_FUERZA]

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
    {"nombre": "Press militar", "rep_min": 6, "rep_max": 10, "incremento_kg": INC_BARRA,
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
    {"nombre": "Reverse fly en máquina", "rep_min": 10, "rep_max": 12, "incremento_kg": INC_POLEA_MAQUINA,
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


# ---------- Videos de técnica ----------
# Uno por ejercicio (nombre exacto -> link). Elegidos por Claude desde búsquedas en YouTube
# (en español, priorizando "técnica" o "paso a paso"); PENDIENTE de revisión por mí.
# Para cambiar uno, reemplaza el link; para quitarlo, borra la línea. Se aplica al abrir la app.
VIDEOS = {
    # Push
    "Press de banca": "https://www.youtube.com/watch?v=pLWGR3sMz2c",
    "Press inclinado con mancuernas": "https://www.youtube.com/watch?v=oTD5g77GgSA",
    "Press inclinado con barra": "https://www.youtube.com/watch?v=RkveusFgV30",
    "Press militar": "https://www.youtube.com/watch?v=OHxSwnkSxB8",
    "Press de hombro con mancuernas": "https://www.youtube.com/watch?v=96xeqjYXkT4",
    "Press de pecho en máquina": "https://www.youtube.com/watch?v=iBAUNsrwWdI",
    "Fondos en paralelas": "https://www.youtube.com/watch?v=OgjaUueRiII",
    "Aperturas en polea": "https://www.youtube.com/watch?v=TmYsga_aOfo",
    "Elevaciones laterales": "https://www.youtube.com/watch?v=OXLuvI4GF7E",
    "Elevaciones laterales con mancuernas": "https://www.youtube.com/watch?v=V3LaKO8iZUE",
    "Extensión de tríceps en polea": "https://www.youtube.com/watch?v=Fv7v6IAHc0I",
    "Extensión de tríceps sobre la cabeza": "https://www.youtube.com/watch?v=CYQHupoTGj0",
    # Pull
    "Pull over": "https://www.youtube.com/watch?v=kYiGU8o_yvk",
    "Remo": "https://www.youtube.com/watch?v=5Gg2OPlCkuE",
    "Pull-up": "https://www.youtube.com/watch?v=8mhDd9Ahl1M",
    "Jalón al pecho": "https://www.youtube.com/watch?v=HeX22vxgnsU",
    "Remo en polea sentado": "https://www.youtube.com/watch?v=nwdptbhYjTw",
    "Remo con mancuerna a una mano": "https://www.youtube.com/watch?v=Vvnw0EYAlgc",
    "Remo en máquina con pecho apoyado": "https://www.youtube.com/watch?v=S9nhkP0A7Fg",
    "Face pull": "https://www.youtube.com/watch?v=xiyvM5O11Dc",
    "Reverse fly en máquina": "https://www.youtube.com/watch?v=m75WN7wzNMI",  # en inglés
    "Curl bayesiano": "https://www.youtube.com/watch?v=6EhVR7cItto",
    "Curl con barra": "https://www.youtube.com/watch?v=z5RwgAMUEQo",
    "Curl martillo": "https://www.youtube.com/watch?v=mPvlpDWIoDA",
    "Curl inclinado con mancuernas": "https://www.youtube.com/watch?v=ysEVZPMY0Y8",
    # Legs
    "Sentadilla búlgara": "https://www.youtube.com/watch?v=l5c49YVRYjM",
    "Extensión de cuádriceps": "https://www.youtube.com/watch?v=rf5Nxw0vaOc",
    "Sentadilla con barra": "https://www.youtube.com/watch?v=9D7zI27gFHM",
    "Peso muerto rumano": "https://www.youtube.com/watch?v=rjvlSfZ-PQw",
    "Hip thrust con barra": "https://www.youtube.com/watch?v=2DVaazHpotc",
    "Prensa de piernas": "https://www.youtube.com/watch?v=ccDlOeZ90hs",
    "Sentadilla hack": "https://www.youtube.com/watch?v=o-1-iESUb-I",
    "Zancadas con mancuernas": "https://www.youtube.com/watch?v=Dg9DX9Tv62k",
    "Curl femoral sentado": "https://www.youtube.com/watch?v=btw83p9ffTU",
    "Curl femoral acostado": "https://www.youtube.com/watch?v=dgC_vfiXVHg",
    "Aducción de cadera en máquina": "https://www.youtube.com/watch?v=Bsv-KJqVFCo",
    "Elevación de talones de pie": "https://www.youtube.com/watch?v=ap12w0XNShg",
    # Core
    "Crunch en polea": "https://www.youtube.com/watch?v=Omi_cqR3xzI",
}


# ---------- Filtro por tipo de día ----------
GRUPOS_POR_DIA = {  # None = todos los ejercicios
    "Upper": {"push", "pull", "core"},
    "Lower": {"legs", "core"},
    "Auxiliares": None,  # lo que no alcanzaste a hacer: cualquier grupo
    "Todos": None,
}


def _sin_tildes(texto: str) -> str:
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()


def filtrar_ejercicios(ejercicios: list[dict], tipo_dia: str) -> list[dict]:
    """Los ejercicios que corresponden a ese tipo de día, en orden alfabético (sin importar tildes)."""
    grupos = GRUPOS_POR_DIA[tipo_dia]
    visibles = [e for e in ejercicios if grupos is None or e["grupo"] in grupos]
    return sorted(visibles, key=lambda ejercicio: _sin_tildes(ejercicio["nombre"]))


# Ejercicios que cambiaron de nombre (tuyos o de la base): al abrir, la app renombra el que ya está guardado
# en vez de crear otro. Así no queda el nombre viejo sobrando en la lista. Nombre viejo -> nombre nuevo.
RENOMBRADOS = {
    "Pájaros en máquina": "Reverse fly en máquina",  # 27-12-2026: «pájaros» se entiende menos que el nombre en inglés
    "Pájaro con mancuernas": "Reverse fly con mancuernas",
    "Pájaro en polea": "Reverse fly en polea",
    "Press militar con barra": "Press militar",  # 27-12-2026: se distingue de «Press militar en máquina»
}


def cargar_configuracion(conexion) -> None:
    """Crea las tablas y carga (o actualiza) los modos, tus ejercicios y la base grande."""
    db.crear_tablas(conexion)
    for modo in MODOS:
        db.guardar_modo(conexion, **modo)
    modo_id = db.id_del_modo(conexion, MODO_HIPERTROFIA["nombre"])  # los ejercicios parten en hipertrofia
    db.renombrar_ejercicios(conexion, RENOMBRADOS)  # antes de cargar: si no, el nuevo nombre crearía otro
    for ejercicio in EJERCICIOS:
        db.guardar_ejercicio(conexion, modo_id=modo_id, video=VIDEOS.get(ejercicio["nombre"]), **ejercicio)
    # Fase 3: la base grande, en orden alfabético junto a los tuyos. Import aquí adentro porque
    # base_ejercicios usa nuevo_ejercicio, que a su vez importa este archivo.
    from base_ejercicios import cargar_base
    cargar_base(conexion, modo_id)
