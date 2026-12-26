# Fuentes de los parámetros del modo hipertrofia

> **Estado:** Claude encontró cada estudio y resumió lo que dicen sus resúmenes (abstracts)
> y fichas en PubMed/Springer. **No leyó los textos completos.** Revisa cada uno y marca [x]
> en "Verificada" cuando estés de acuerdo con el resumen.

| Parámetro | Valor actual | Fuente | Verificada |
|---|---|---|---|
| Rango de repeticiones | 6 a 12 | Schoenfeld et al. 2017 | [ ] |
| RIR objetivo | 1 a 3 | Zourdos et al. 2016 (la escala) + Refalo et al. 2023 (cuánto acercarse al fallo) | [ ] |
| Descanso | 2–3 min compuestos, 1–2 min aislados | Schoenfeld et al. 2016 | [ ] |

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
