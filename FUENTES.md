# Fuentes de los parámetros del modo hipertrofia

> **BORRADOR — NINGUNA FUENTE ESTÁ VERIFICADA.** Son candidatas que recordó Claude.
> Antes de mostrarlas en la app hay que encontrar cada estudio, leer al menos el resumen
> y confirmar que dice lo que se le atribuye. Al verificar una, marcarla con [x].

| Parámetro | Valor actual | Fuente candidata | Verificada |
|---|---|---|---|
| Rango de repeticiones | 6 a 12 | Schoenfeld, Grgic, Ogborn y Krieger (2017). *Strength and hypertrophy adaptations between low- vs. high-load resistance training: a systematic review and meta-analysis.* Journal of Strength and Conditioning Research. | [ ] |
| RIR (escala) | 1 a 3 | Zourdos et al. (2016). *Novel resistance training–specific rating of perceived exertion scale measuring repetitions in reserve.* Journal of Strength and Conditioning Research. | [ ] |
| RIR (qué tan cerca del fallo) | 1 a 3 | Refalo, Helms, Trexler, Hamilton y Fyfe (2023). *Influence of resistance training proximity-to-failure on skeletal muscle hypertrophy: a systematic review with meta-analysis.* Sports Medicine. | [ ] |
| Descanso | 2–3 min compuestos, 1–2 min aislados | Schoenfeld et al. (2016). *Longer interset rest periods enhance muscle strength and hypertrophy in resistance-trained men.* Journal of Strength and Conditioning Research. | [ ] |

## Qué se espera encontrar (a confirmar al leer)

- **Rango:** que la hipertrofia es parecida en un rango amplio de cargas si las series se llevan cerca del fallo. Si es así, el 6–12 es una **convención práctica**, no un límite fisiológico, y la app debería decirlo así.
- **RIR:** la escala que mide el esfuerzo como "repeticiones que te quedaban", y cuánto importa acercarse al fallo para crecer.
- **Descanso:** que descansos más largos (~3 min) no perjudican, y pueden favorecer, la hipertrofia en personas entrenadas. Ojo: el estudio probablemente no distingue compuestos y aislados; esa separación podría ser convención y habría que decirlo.

## Cuando esté verificado

Cambiar `"fuente"` en `MODO_HIPERTROFIA` (`configuracion.py`) por una cita corta, por ejemplo
`"Schoenfeld 2017; Zourdos 2016; Refalo 2023; Schoenfeld 2016"`. La app ya la muestra bajo la sugerencia.
