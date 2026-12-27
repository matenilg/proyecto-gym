# Plan de la Fase 3 (propuesta, sin código)

Borrador preparado por Claude el 27-12-2026 para revisarlo antes de empezar la Fase 3.
**Actualización 27-12-2026: los puntos 1 a 4 ya están implementados** (ver PROYECTO.md); las decisiones de cada punto se tomaron con un supuesto razonable y quedan como dudas para el usuario. Cada punto termina con las decisiones que necesito de ti.
La Fase 3 empieza solo cuando tú lo digas.

Ya adelantado: **app instalable (Fornnido)**, hecha el 26-12-2026.

---

## Orden recomendado

| # | Qué | Por qué en este orden | Tamaño |
|---|---|---|---|
| 1 | Temporizador de descanso | Se usa en cada serie: es lo que más cambia el día a día en el gym | Mediano |
| 2 | Calentamiento sugerido | Usa datos que la app ya tiene (el peso de trabajo de hoy) | Chico |
| 3 | Base de ejercicios grande | Hace más fácil «Agregar ejercicio» (buscar en vez de escribir todo) | Mediano |
| 4 | Modo fuerza | Necesita fuentes revisadas por ti, como el modo hipertrofia | Mediano |

---

## 1. Temporizador de descanso

**Idea:** al tocar «Guardar serie» parte solo una cuenta regresiva con el descanso del ejercicio (compuesto o aislado). Al terminar, el teléfono vibra y suena.

**Diseño propuesto:**
- El reloj corre en JavaScript dentro de la página (un componente pequeño), no en Python. Si Python tuviera que actualizar la pantalla cada segundo, la app se pondría lenta en el teléfono.
- Duración: el modo dice «2 a 3 min» en compuestos y «1 a 2 min» en aislados. Propuesta: partir en el **mínimo** (2 min y 1 min) y tener botones **+30 s / −30 s** y **Saltar**.
- Mientras corre, la pantalla no se apaga (*Wake Lock*, una función del navegador).

**Limitaciones conocidas (hay que probarlas en el teléfono):**
- Si bloqueas el teléfono o cambias de app, Android pausa la página: la vibración y el sonido podrían no llegar. Mantener la pantalla encendida evita esto en la mayoría de los casos.
- Vibrar y sonar desde un componente puede requerir que hayas tocado la pantalla antes. Tocar «Guardar serie» cuenta, así que debería funcionar.

**Decisiones que necesito de ti:**
1. ¿Parte solo al guardar una serie, o con un botón?
2. ¿Duración en el mínimo del rango, el máximo, o una que tú fijes por ejercicio?
3. ¿Vibración, sonido o ambos?

---

## 2. Calentamiento sugerido

**Idea:** antes de la primera serie de un ejercicio **compuesto**, la app muestra las series de aproximación hacia el peso de trabajo de hoy (el sugerido).

**Diseño propuesto:**
- Una tabla chica, por ejemplo con 65 kg de trabajo en banca: barra sola × 10 · 30 kg × 6 · 45 kg × 3 · 55 kg × 1.
- Porcentajes del peso de trabajo, redondeados al salto disponible (discos de 2,5 kg, mancuernas de 5 lb).
- Solo se muestra; no se registra ni cuenta para la progresión.
- En aislados no se muestra, o se muestra una sola serie liviana.

**Fuente:** los porcentajes (ej. 40-60-80 %) son una **convención** de entrenadores, no un estudio. Igual que con el modo hipertrofia, busco fuentes y las resumo en `FUENTES.md` para que tú las marques ✔.

**Decisiones que necesito de ti:**
1. ¿Cuántas series de calentamiento sueles hacer hoy? (para calibrar)
2. ¿Solo en compuestos?
3. ¿Peso de la barra olímpica: 20 kg?

---

## 3. Base de ejercicios grande

**Idea:** en «➕ Agregar ejercicio», buscar en una lista grande (cientos de ejercicios) en vez de escribir todo a mano. Al elegir uno se llenan grupo, tipo y equipo.

**Opciones:**

| | Fuente | A favor | En contra |
|---|---|---|---|
| A | **free-exercise-db** (lista abierta en GitHub, ~800 ejercicios en JSON) | Se descarga una vez y va dentro de la app: funciona sin internet | Está en inglés: habría que traducir los nombres |
| B | **wger** (API pública) | Mucho contenido, algo en español | Necesita internet en cada búsqueda |
| C | MuscleWiki | Videos | Pide clave: quedaría pública en la página (ya descartado) |

**Recomendación:** A. Traduzco los nombres de una vez (los reviso contigo como hicimos con los 30 ejercicios) y queda dentro de la app. Antes de usarla verifico su licencia.

**Decisiones que necesito de ti:**
1. ¿Te sirve una lista grande, o prefieres seguir con tus 38 + los que agregues?
2. Si es la A: ¿traducimos todo o solo los que tengan equipo de tu gym?

---

## 4. Modo fuerza

**Idea:** un segundo modo, además de hipertrofia, para ejercicios donde buscas fuerza máxima (ej. sentadilla o banca en un bloque de fuerza).

**Lo que ya existe:** la base tiene una tabla de **modos** y cada ejercicio apunta a uno. Agregar un modo es casi solo configuración.

**Diseño propuesto (por confirmar con fuentes):**
- Rango más bajo (ej. 3–6 reps), descanso más largo (ej. 3–5 min) y RIR 1–3.
- Elegir el modo por ejercicio (en ⚙️ Opciones, escondido como el salto).
- ¿Misma doble progresión con otro rango, o progresión por carga (subir peso cada sesión que se cumple)? Se decide con las fuentes.

**Fuentes:** busco y resumo estudios en `FUENTES.md` para tu ✔, igual que con hipertrofia.

**Decisiones que necesito de ti:**
1. ¿En qué ejercicios lo usarías?
2. ¿Cambiarías de modo por bloques (ej. 6 semanas) o fijo por ejercicio?

---

## 5. Asistente con IA (DESCARTADO por ahora, 27-12-2026)

Decisión del usuario: no se desarrolla por ahora. Queda el análisis por si se retoma.

**Idea:** preguntarle cosas como «¿por qué me sugiere bajar el remo?» y que responda con tus datos y con las fuentes de `FUENTES.md`.

**El problema principal: la clave.** Un servicio de IA necesita una clave secreta y cobra por uso. La página es pública, así que la clave **no puede ir en el código**. Opciones:

| | Cómo | A favor | En contra |
|---|---|---|---|
| A | Pegas tu clave en la app y queda guardada **solo en tu teléfono** | Sin servidor | Si alguien usa tu teléfono, puede usar la clave |
| B | Un servidor pequeño propio guarda la clave | La clave nunca está en el teléfono | Hay que mantener un servidor (más trabajo, quizá costo) |
| C | No integrarlo: un botón «Copiar resumen» que arma un texto con tus datos para pegarlo en un chat de IA | Cero riesgo y cero costo | No es automático |

**Recomendación:** empezar por la **C**, que es útil desde el primer día y casi no tiene riesgo. Pasar a A solo si la C se queda corta. Los detalles técnicos del servicio de IA (modelos, costos, límites) los reviso en su documentación oficial cuando lleguemos, no de memoria.

**Decisiones que necesito de ti:**
1. ¿Qué preguntas le harías? (define qué datos necesita)
2. ¿Te sirve la C como primer paso?

---

## 6. Más de un usuario (DESCARTADO, 27-12-2026)

Decisión del usuario: innecesario, porque cada teléfono ya guarda sus propios datos.

**Lo que ya pasa hoy:** cada teléfono tiene su propia base. Si otra persona instala Fornnido en **su** teléfono, ya tiene sus datos separados.

**Solo haría falta** si dos personas usan **el mismo teléfono**: se agregaría un selector de perfil (cada perfil, su propia base).

**Decisión que necesito de ti:** ¿quién más la usaría, y en qué teléfono? Si la respuesta es «nadie» o «cada uno en el suyo», propongo sacarlo de la Fase 3.

---

## Mejoras chicas que salieron de la revisión del 27-12-2026

No son de la Fase 3. Las aprobadas ya se corrigieron; las que quedan opcionales están en los pendientes de `PROYECTO.md`.
