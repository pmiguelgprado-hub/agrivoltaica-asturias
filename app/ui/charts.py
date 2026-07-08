"""Gráficas reutilizables (Plotly) con la paleta verde. Canteadas del dashboard It-8.

Cada función devuelve una figura; las ventanas deciden dónde colocarla. Una protagonista
por ventana (regla de organización del rediseño).
"""
from __future__ import annotations

import plotly.graph_objects as go

from app.core.solar import MESES
from app.ui.theme import PLOT, VERDE, VERDE2, TEAL, SOL, GRIS, GRIS_CLARO, PIZARRA, es


def donut(pct: float, color: str, height: int = 210) -> go.Figure:
    """Sin título propio: el Plotly title no envuelve en columnas estrechas y se
    recorta (bug It-20). El título va como HTML fuera de la figura (ver resumen.py)."""
    pct = max(0.0, min(100.0, pct))
    fig = go.Figure(go.Pie(values=[pct, 100 - pct], hole=.72, sort=False,
                           marker=dict(colors=[color, GRIS_CLARO]),
                           textinfo="none", hoverinfo="skip"))
    plot = {**PLOT, "margin": dict(l=10, r=10, t=8, b=8)}
    fig.update_layout(showlegend=False, height=height,
                      annotations=[dict(text=f"<b>{es(pct)}%</b>", x=.5, y=.5,
                                        font=dict(size=max(18, height // 7), color=PIZARRA),
                                        showarrow=False)],
                      **plot)
    return fig


def gauge_thi(valor: float) -> go.Figure:
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=valor,
        number=dict(font=dict(size=34, color=PIZARRA), valueformat=".0f"),
        gauge=dict(
            axis=dict(range=[50, 100], tickwidth=1, tickcolor=GRIS),
            bar=dict(color=PIZARRA, thickness=.18),
            steps=[dict(range=[50, 72], color="#c6e7d4"),
                   dict(range=[72, 80], color="#ffe08a"),
                   dict(range=[80, 90], color="#f6b26b"),
                   dict(range=[90, 100], color="#e06666")],
            threshold=dict(line=dict(color=PIZARRA, width=4), value=valor))))
    fig.update_layout(height=250, title=dict(
        text="Estrés térmico del ganado (THI)", x=.5, font=dict(size=14, color=PIZARRA)), **PLOT)
    return fig


def dia_curva(gen_dia: list[float], carga: list[float]) -> go.Figure:
    """Día medio: generación solar vs consumo de la granja (gráfica-historia)."""
    horas = list(range(24))
    fig = go.Figure()
    fig.add_scatter(x=horas, y=gen_dia, name="Generación solar", mode="lines",
                    line=dict(color=SOL, width=3), fill="tozeroy",
                    fillcolor="rgba(217,138,38,.12)")
    fig.add_scatter(x=horas, y=carga, name="Consumo de la granja", mode="lines",
                    line=dict(color=TEAL, width=3))
    fig.update_layout(height=320, xaxis=dict(title="Hora del día", dtick=3, ticksuffix="h"),
                      yaxis=dict(title="kWh/h"), legend=dict(orientation="h", y=-.25),
                      title=dict(text="El sol pega al mediodía; el ordeño, al alba y al ocaso",
                                 font=dict(size=14)), **PLOT)
    return fig


def mensual_bars(energia_mensual: list[float]) -> go.Figure:
    """El mejor mes en verde brand y el peor en tinte claro: la estacionalidad
    (KPI de la ventana Recurso) se ve de un vistazo."""
    i_max = energia_mensual.index(max(energia_mensual))
    i_min = energia_mensual.index(min(energia_mensual))
    colores = [VERDE if i == i_max else "#bcd9c9" if i == i_min else VERDE2
               for i in range(len(energia_mensual))]
    fig = go.Figure(go.Bar(x=MESES, y=[round(x) for x in energia_mensual],
                           marker_color=colores, hovertemplate="%{x}<br>%{y} kWh<extra></extra>"))
    fig.update_layout(height=320, xaxis=dict(categoryorder="array", categoryarray=MESES),
                      yaxis=dict(title="kWh"),
                      title=dict(text="Energía generada por mes", font=dict(size=14)), **PLOT)
    return fig


def firma_heat(matriz: list[list[float]]) -> go.Figure:
    fig = go.Figure(go.Heatmap(z=matriz, x=[f"{h}h" for h in range(24)], y=MESES,
                               colorscale=[[0, "#ffffff"], [.5, SOL], [1, "#7a4a08"]],
                               colorbar=dict(title="kWh"),
                               hovertemplate="%{y} · %{x}<br>%{z:.1f} kWh<extra></extra>"))
    fig.update_layout(height=340, yaxis=dict(autorange="reversed"),
                      title=dict(text="Firma solar (hora × mes)", font=dict(size=14)), **PLOT)
    return fig


def split_bar(pct_a: float, label_a: str, label_b: str, titulo: str) -> go.Figure:
    """Barra horizontal apilada A/B (reutilizable: luz al pasto, reparto de CAPEX…).

    El porcentaje va DENTRO de cada segmento; el eje sobra (y su fila de ticks
    chocaba con la leyenda)."""
    fig = go.Figure()
    fig.add_bar(y=[""], x=[pct_a], orientation="h", name=label_a,
                marker_color=VERDE2, text=[f"{es(pct_a)} %"],
                textposition="inside", insidetextanchor="middle",
                textfont=dict(color="white", size=15, family="IBM Plex Sans, sans-serif"),
                hovertemplate=label_a + " %{x:.0f}%<extra></extra>")
    fig.add_bar(y=[""], x=[100 - pct_a], orientation="h", name=label_b,
                marker_color="#9bb0a6", text=[f"{es(100 - pct_a)} %"],
                textposition="inside", insidetextanchor="middle",
                textfont=dict(color=PIZARRA, size=15, family="IBM Plex Sans, sans-serif"),
                hovertemplate=label_b + " %{x:.0f}%<extra></extra>")
    fig.update_layout(barmode="stack", height=150,
                      xaxis=dict(range=[0, 100], visible=False),
                      yaxis=dict(showticklabels=False),
                      legend=dict(orientation="h", y=-.35, traceorder="normal"),
                      title=dict(text=titulo, font=dict(size=14)), **PLOT)
    return fig


def sensibilidad_lines(premiums: list[int], curvas: dict[int, list[float]],
                       premium_actual: int, ayuda_actual: int,
                       payback_actual: float) -> go.Figure:
    """Payback vs sobrecoste de estructura, una línea por nivel de ayuda.

    El punto SOL marca el escenario del panel lateral. La asunción más incierta del
    modelo (sobrecoste de la pérgola) se enseña como rango, no como número."""
    colores = {0: GRIS, 20: TEAL, 40: VERDE2, 65: VERDE}
    fig = go.Figure()
    for ayuda, fila in curvas.items():
        nombre = "Sin ayuda" if ayuda == 0 else f"Ayuda {ayuda} %"
        fig.add_scatter(x=premiums, y=fila, mode="lines", name=nombre,
                        line=dict(color=colores.get(ayuda, GRIS), width=2.5),
                        hovertemplate="+%{x} % estructura<br>%{y:.1f} años<extra>" + nombre + "</extra>")
    fig.add_scatter(x=[premium_actual], y=[payback_actual], mode="markers",
                    marker=dict(color=SOL, size=11, line=dict(color="white", width=2)),
                    name="Tu escenario",
                    hovertemplate=f"Tu escenario: ayuda {ayuda_actual} %, "
                                  "+%{x} %<br>%{y:.1f} años<extra></extra>")
    fig.update_layout(height=340, xaxis=dict(title="Sobrecoste de la estructura", ticksuffix=" %"),
                      yaxis=dict(title="Años hasta recuperar", rangemode="tozero"),
                      legend=dict(orientation="h", y=-.28),
                      title=dict(text="Años de retorno según el sobrecoste de la pérgola",
                                 font=dict(size=14)), **PLOT)
    return fig


def cashflow_compare(acum_a: list[float], acum_b: list[float]) -> go.Figure:
    """Flujo acumulado de dos escenarios superpuestos (Comparar)."""
    fig = go.Figure()
    fig.add_scatter(x=list(range(len(acum_a))), y=acum_a, mode="lines",
                    line=dict(color=VERDE, width=3), name="Tu escenario",
                    hovertemplate="Año %{x}<br>%{y:,.0f} €<extra>Tu escenario</extra>")
    fig.add_scatter(x=list(range(len(acum_b))), y=acum_b, mode="lines",
                    line=dict(color=TEAL, width=3, dash="dot"), name="Variante",
                    hovertemplate="Año %{x}<br>%{y:,.0f} €<extra>Variante</extra>")
    fig.add_hline(y=0, line=dict(color=GRIS, dash="dash", width=1))
    fig.update_layout(height=340, xaxis=dict(title="Año", dtick=5),
                      yaxis=dict(title="€ acumulados"),
                      legend=dict(orientation="h", y=-.25),
                      title=dict(text="Dónde cruza cero cada escenario: ahí se recupera "
                                      "la inversión", font=dict(size=14)), **PLOT)
    return fig


def mapa_ubicacion(lat: float, lon: float, etiqueta: str) -> go.Figure:
    """Mini-mapa con la finca marcada (teselas OSM vía MapLibre, sin token)."""
    fig = go.Figure(go.Scattermap(
        lat=[lat], lon=[lon], mode="markers",
        marker=dict(size=15, color=VERDE), text=[etiqueta], hoverinfo="text"))
    fig.update_layout(
        map=dict(style="open-street-map", center=dict(lat=lat, lon=lon), zoom=8.2),
        height=230, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor="white",
        showlegend=False)
    return fig


def cashflow_line(acumulado: list[float], payback_anio: float | None) -> go.Figure:
    """Flujo de caja acumulado al horizonte elegido (€). Cruza cero en el payback."""
    anios = list(range(len(acumulado)))
    fig = go.Figure()
    fig.add_scatter(x=anios, y=acumulado, mode="lines", line=dict(color=VERDE, width=3),
                    name="Flujo acumulado", hovertemplate="Año %{x}<br>%{y:,.0f} €<extra></extra>")
    fig.add_hline(y=0, line=dict(color=GRIS, dash="dash", width=1))
    if payback_anio is not None and payback_anio < len(acumulado):
        fig.add_scatter(x=[payback_anio], y=[0], mode="markers+text",
                        marker=dict(color=SOL, size=10), text=[f"recupera ≈ año {payback_anio:.0f}"],
                        textposition="top center", showlegend=False)
    fig.update_layout(height=340, xaxis=dict(title="Año", dtick=5),
                      yaxis=dict(title="€ acumulados"),
                      title=dict(text=f"Flujo de caja acumulado a {len(acumulado) - 1} años",
                                 font=dict(size=14)),
                      showlegend=False, **PLOT)
    return fig
