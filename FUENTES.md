# Fuentes de los parámetros del modo hipertrofia

> **Estado:** resúmenes hechos por Claude a partir de los abstracts y fichas en PubMed/Springer.
> **Revisados y aprobados por el usuario el 26-12-2026.** La cita corta está cargada en `configuracion.py`.

| Parámetro | Valor actual | Fuente | Verificada |
|---|---|---|---|
| Rango de repeticiones | 6 a 12 | Schoenfeld et al. 2017 | [x] |
| RIR objetivo | 1 a 3 | Zourdos et al. 2016 (la escala) + Refalo et al. 2023 (cuánto acercarse al fallo) | [x] |
| Descanso | 2–3 min compuestos, 1–2 min aislados | Schoenfeld et al. 2016 | [x] |

---

## 1. Rango de repeticiones — Schoenfeld, Grgic, Ogborn y Krieger (2017)

*Strength and Hypertrophy Adaptations Between Low- vs. High-Load Resistance Training: A Systematic Review and Meta-analysis.* Journal of Strength and Conditioning Research 31(12): 3508–3523. DOI 10.1519/JSC.0000000000002200. [PubMed](https://pubmed.ncbi.nlm.nih.gov/28834797/)

- **Qué hizo:** meta-análisis de 21 estudios que comparan carga baja (≤60 % del 1RM) con carga alta (>60 % del 1RM).
- **Qué encontró:** la **fuerza** (1RM) sube más con cargas altas; la **hipertrofia** es similar en todo el rango de cargas, **siempre que las series se lleven cerca del fallo**.
- **Qué significa para la app:** el 6–12 **no es un límite fisiológico**: es una convención práctica (pesos manejables, series no eternas). La fuente respalda "cualquier rango sirve si es cerca del fallo", no el 6–12 en sí. La app debería decirlo así.

## 2. RIR — Zourdos et al. (2016)

*Novel Resistance Training–Specific Rating of Perceived Exertion Scale Measuring Repetitions in Reserve.* Journal of Strength and Conditioning Research 30(1): 267–275. [Repositorio AUT](https://openrepository.aut.ac.nz/items/efef3b25-6701-4fb5-bb82-55fcd2a26027/full)

- **Qué hizo:** propuso la escala RPE basada en repeticiones en reserva: RPE 10 = 0 RIR, RPE 9 = 1 RIR, etc.
- **Qué encontró:** la escala es práctica para regular la carga del día.
- **Ojo:** un estudio posterior del mismo grupo (2021) encontró que **el RIR se estima peor en series largas**. Relevante para tus ejercicios de 10–12 repeticiones: ahí tu RIR anotado será menos preciso.
- **Qué significa para la app:** respalda **usar** el RIR como medida, no el rango 1–3 en sí.

## 3. Cuánto acercarse al fallo — Refalo, Helms, Trexler, Hamilton y Fyfe (2023)

*Influence of Resistance Training Proximity-to-Failure on Skeletal Muscle Hypertrophy: A Systematic Review with Meta-analysis.* Sports Medicine 53(3): 649–665. DOI 10.1007/s40279-022-01784-y. [PubMed](https://pubmed.ncbi.nlm.nih.gov/36334240/) · [Texto completo (PMC)](https://pmc.ncbi.nlm.nih.gov/articles/PMC9935748)

- **Qué encontró:** al juntar todos los estudios, un efecto pequeño a favor de ir al fallo; pero al separar por cómo cada estudio definía "fallo", **no hubo ventaja** de entrenar al fallo frente a quedarse cerca. Conclusión de los autores: no hay evidencia de que el fallo sea superior para hipertrofia.
- **Matiz:** sugieren que la relación cercanía-al-fallo / crecimiento **no es lineal** (acercarse importa, llegar al 0 no agrega mucho).
- **Qué significa para la app:** respalda la regla "no subir si llegaste al tope con RIR 0" y apuntar a 1–3 RIR. El número exacto (1–3) sigue siendo una elección práctica.

## 4. Descanso — Schoenfeld et al. (2016)

*Longer Interset Rest Periods Enhance Muscle Strength and Hypertrophy in Resistance-Trained Men.* Journal of Strength and Conditioning Research. [PubMed](https://pubmed.ncbi.nlm.nih.gov/26605807/)

- **Qué hizo:** 21 hombres entrenados, 1 min vs. 3 min de descanso entre series.
- **Qué encontró:** con 3 min, más fuerza (sentadilla y banca) y más grosor muscular en el muslo (tendencia en el tríceps).
- **Ojo:** estudio chico. Una revisión sistemática de 2017 concluyó que **tanto descansos cortos (≤60 s) como largos (>60 s) pueden servir** para hipertrofia.
- **Qué significa para la app:** respalda 2–3 min en compuestos. **No compara compuestos con aislados**: el "1–2 min en aislados" es convención, y la app debería decirlo.

---

## Propuesta de texto para la app

Cuando verifiques, cambiar `"fuente"` en `MODO_HIPERTROFIA` (`configuracion.py`) por algo como:

> Rango: convención; la hipertrofia es similar en muchos rangos si se entrena cerca del fallo (Schoenfeld 2017). RIR: escala de Zourdos 2016; el fallo no es superior (Refalo 2023). Descanso: 3 min favorece en compuestos (Schoenfeld 2016); aislados, convención.

---

# Fuentes de la Fase 3 (modo fuerza y calentamiento) — PENDIENTE de tu ✔

Buscadas y resumidas por Claude el 27-12-2026. Ya están cargadas en la app; revísalas igual que las de hipertrofia y marca ✔ o pide cambios.

## 5. Modo fuerza: rango — Schoenfeld, Grgic, Ogborn y Krieger (2017) ☐
- Link: https://pubmed.ncbi.nlm.nih.gov/28834797/
- **Qué hizo:** metaanálisis de 21 estudios (al menos 6 semanas), con cargas bajas (≤60 % 1RM) vs. altas (>60 % 1RM), todas las series al fallo.
- **Qué encontró:** con cargas altas, **más fuerza máxima (1RM)**. La hipertrofia fue similar con ambas cargas.
- **Qué significa para la app:** respalda entrenar pesado para fuerza. El rango **3–6 reps es convención**: el estudio no fija un número.

## 6. Modo fuerza: cuánto acercarse al fallo — Robinson et al. (2024) ☐
- Link: https://rke.abertay.ac.uk/en/publications/exploring-the-dose-response-relationship-between-estimated-resist/ (publicado en Sports Medicine)
- **Qué encontró:** la cercanía al fallo **casi no cambia la ganancia de fuerza**. En cambio, sí importa para la hipertrofia.
- **Ojo:** el RIR de los estudios fue **estimado** por los autores, y es un análisis exploratorio.
- **Qué significa para la app:** RIR 1–3 en fuerza. No hace falta llegar al fallo.

## 7. Modo fuerza: descanso — de Salles et al. (2009) ☐
- Link: https://pubmed.ncbi.nlm.nih.gov/19691365/
- **Qué es:** revisión sobre el descanso entre series en entrenamiento de fuerza.
- **Qué concluye:** para fuerza máxima, **3–5 min** en ejercicios con varias articulaciones.
- **Ojo:** un metaanálisis más reciente (Frontiers in Sports and Active Living, 2024: https://www.frontiersin.org/articles/10.3389/fspor.2024.1429789/full) no encontró evidencia clara de que descansar más dé más fuerza. Por eso la app parte el temporizador en el mínimo (3 min) y deja sumar 30 s.
- **En aislados:** "2 a 3 min" es convención.

## 8. Calentamiento — Ribeiro et al. (2020) ☐
- Link: https://pubmed.ncbi.nlm.nih.gov/32971729/
- **Qué hizo:** 40 hombres entrenados hicieron 3 × 6 al 80 % de su máximo en sentadilla y banca, después de distintos calentamientos. Uno de ellos fue **progresivo: 6 reps al 40 % y 6 al 80 % de la carga de trabajo**.
- **Qué encontró:** calentar con **pocas reps y poco peso no alcanza**. El calentamiento específico mejoró el rendimiento.
- **Ojo:** una revisión de 2021 de los mismos autores dice que la carga óptima de calentamiento **todavía no está clara**.
- **Qué significa para la app:** 2 series, al 40 % (6 reps) y al 80 % (6 reps, o el mínimo del rango si es menor, ej. 3 en fuerza). Se redondea hacia abajo a pesos que existen, y la barra sola es el mínimo.
- **Convenciones (sin estudio detrás):**
  - Solo en compuestos.
  - En dominadas o fondos con lastre: una serie sin lastre × 3.
