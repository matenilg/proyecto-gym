"""Gráficos de línea con la paleta de Fornnido.

Usa Altair, que viene con Streamlit (st.line_chart lo usa por dentro): no es una librería nueva.
Frente a st.line_chart:
- El eje Y NO parte en 0: muestra el rango de los datos, así un cambio de 80 a 82 se nota.
- Fechas como dd/mm (st.line_chart las ponía en inglés: «Thu 03»).
- Línea lava con puntos (cada punto es una sesión).
"""

import altair as alt
import pandas as pd

COLOR_LINEA = "#E8590C"  # lava (primaryColor de .streamlit/config.toml)


def rango_eje(valores: list[float]) -> tuple[float, float]:
    """Mínimo y máximo del eje Y, con un margen para que la línea no toque los bordes.

    Si todos los valores son iguales (ej. 5 sesiones con 60 kg), el margen se calcula
    sobre el valor, para que la línea quede al medio y no pegada arriba.
    """
    minimo, maximo = min(valores), max(valores)
    margen = (maximo - minimo) * 0.15 or max(abs(maximo) * 0.05, 1)
    return minimo - margen, maximo + margen


def fechas_del_eje(fechas: list, maximo: int = 4) -> list:
    """Hasta `maximo` fechas de sesiones, repartidas de la primera a la última, para rotular el eje.

    (Vega toma tickCount solo como sugerencia en ejes de fechas y amontonaba los rótulos.)
    """
    fechas = sorted(set(fechas))
    if len(fechas) <= maximo:
        return fechas
    paso = (len(fechas) - 1) / (maximo - 1)
    return [fechas[round(i * paso)] for i in range(maximo)]


def grafico_linea(tabla: pd.DataFrame, columna: str, alto: int = 180, decimales: int = 1) -> alt.LayerChart:
    """Línea con puntos: fecha (índice de la tabla) contra `columna`."""
    # Nombres internos simples: Altair interpreta paréntesis como funciones («Peso (kg)»).
    datos = pd.DataFrame({"fecha": pd.to_datetime(tabla.index), "valor": tabla[columna].to_numpy()})
    base = alt.Chart(datos).encode(
        x=alt.X("fecha", type="temporal", title=None,
                axis=alt.Axis(format="%d/%m", labelAngle=0, labelOverlap="greedy",
                              values=[alt.DateTime(year=f.year, month=f.month, date=f.day)
                                      for f in fechas_del_eje(datos["fecha"].tolist())])),
        y=alt.Y("valor", type="quantitative", title=None,
                scale=alt.Scale(domain=list(rango_eje(datos["valor"].tolist())), zero=False, nice=True)),
        tooltip=[alt.Tooltip("fecha", type="temporal", title="Fecha", format="%d/%m/%Y"),
                 alt.Tooltip("valor", type="quantitative", title=columna, format=f".{decimales}f")],
    )
    linea = base.mark_line(color=COLOR_LINEA, strokeWidth=2)
    puntos = base.mark_point(color=COLOR_LINEA, filled=True, size=45, opacity=1)
    return (linea + puntos).properties(height=alto)
