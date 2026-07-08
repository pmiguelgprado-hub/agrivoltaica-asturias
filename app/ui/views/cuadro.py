"""Ventana Cuadro de mando — seguimiento económico de la comunidad (patrón Power BI).

Misma gramática que un cuadro de mando de industria: fila de segmentadores (slicers)
arriba, banda de KPI, y gráficas que responden al filtro. Todos los números salen de la
cartera (núcleo real); si no hay cartera, se invita a crearla.
"""
import plotly.graph_objects as go
import streamlit as st

from app.core.cartera import ESTADOS_CARTERA, agregados
from app.ui.theme import (header, kpi, sech, subc, es, PLOT,
                          VERDE, VERDE2, TEAL, SOL, GRIS, PIZARRA)

header("Cuadro de mando",
       "Los resultados económicos de tu comunidad, de un vistazo.")

cartera = st.session_state.get("cartera", [])
if not cartera:
    st.markdown(
        '<div class="verdict">Aún no hay granjas que seguir. Ve a la <b>Cartera de '
        'granjas</b> (menú Comunidad), guarda las granjas que estudies y este cuadro '
        'se montará solo con sus resultados.</div>', unsafe_allow_html=True)
    st.page_link("app/ui/views/cartera.py", label="Ir a la cartera de granjas")
    st.stop()

# ---- segmentadores (slicers) ----
COLOR_ESTADO = {"Prospecto": GRIS, "Estudio": TEAL, "Propuesta": SOL,
                "Instalada": VERDE}
f = st.columns([3, 3])
estados_presentes = [e for e in ESTADOS_CARTERA if any(g.estado == e for g in cartera)]
sel_estados = f[0].pills("Estado", estados_presentes, selection_mode="multi",
                         default=estados_presentes)
lugares = sorted({g.ubicacion for g in cartera})
sel_lugares = f[1].pills("Ubicación", lugares, selection_mode="multi", default=lugares)

vista = [g for g in cartera
         if g.estado in (sel_estados or estados_presentes)
         and g.ubicacion in (sel_lugares or lugares)]
if not vista:
    st.info("Ningún resultado con ese filtro. Quita algún segmentador.")
    st.stop()

# ---- banda de KPI ----
a = agregados(vista)
k = st.columns(6)
kpi(k[0], "green", "Granjas", es(a.n_granjas), "en el filtro")
kpi(k[1], "g2", "Potencia", f"{es(a.kwp_total)} kWp", "instalada o en estudio")
kpi(k[2], "sol", "Ahorro anual", f"{es(a.ahorro_total_eur)} €", "suma de la cartera")
kpi(k[3], "teal", "Energía", f"{es(a.energia_total_kwh / 1000, 1)} MWh", "al año")
kpi(k[4], "green", "CO₂ evitado", f"{es(a.co2_evitado_t_anio, 1)} t", "al año")
kpi(k[5], "g2", "Inversión", f"{es(a.capex_total_eur)} €", "suma de proyectos")

# ---- gráficas ----
sech("Ahorro anual por granja")
orden = sorted(vista, key=lambda g: g.ahorro_anual_eur)
fig = go.Figure(go.Bar(
    x=[g.ahorro_anual_eur for g in orden], y=[g.nombre for g in orden],
    orientation="h", marker_color=[COLOR_ESTADO[g.estado] for g in orden],
    text=[f"{es(g.ahorro_anual_eur)} €" for g in orden], textposition="outside",
    hovertemplate="%{y}: %{x:,.0f} €/año<extra></extra>"))
max_ahorro = max((g.ahorro_anual_eur for g in orden), default=0)
fig.update_layout(**PLOT, height=max(200, 64 * len(orden) + 80), showlegend=False,
                  xaxis=dict(title="€ al año", gridcolor="#eef2f0",
                             range=[0, max_ahorro * 1.18 or 1]),
                  yaxis=dict(tickfont=dict(size=14)))
st.plotly_chart(fig, width="stretch")
st.caption("El color es la fase: gris prospecto, teal estudio, ámbar propuesta, "
           "verde instalada.")

g1, g2c = st.columns(2)
with g1:
    sech("Potencia por fase")
    por_estado = {e: sum(g.kwp for g in vista if g.estado == e)
                  for e in estados_presentes}
    por_estado = {e: v for e, v in por_estado.items() if v > 0}
    fig2 = go.Figure(go.Pie(
        labels=list(por_estado.keys()), values=list(por_estado.values()), hole=.62,
        marker=dict(colors=[COLOR_ESTADO[e] for e in por_estado]),
        textinfo="label+value",
        hovertemplate="%{label}: %{value:,.0f} kWp<extra></extra>"))
    fig2.update_layout(**PLOT, height=290, showlegend=False,
                       annotations=[dict(text=f"{es(a.kwp_total)}<br>kWp",
                                         showarrow=False, font=dict(size=18,
                                         color=PIZARRA, family="Space Grotesk"))])
    st.plotly_chart(fig2, width="stretch")
with g2c:
    sech("Retorno frente a inversión")
    fig3 = go.Figure(go.Scatter(
        x=[g.capex_eur for g in vista], y=[g.payback_anios for g in vista],
        mode="markers+text", text=[g.nombre for g in vista], textposition="top center",
        textfont=dict(size=12, color=GRIS),
        marker=dict(size=[max(10, g.kwp * 0.6) for g in vista],
                    color=[COLOR_ESTADO[g.estado] for g in vista],
                    line=dict(color="white", width=1.5)),
        hovertemplate="%{text}: %{x:,.0f} € · retorno %{y:.1f} años<extra></extra>"))
    xs = [g.capex_eur for g in vista]
    ys = [g.payback_anios for g in vista]
    x_pad = (max(xs) - min(xs)) * .18 or max(xs) * .18 or 1
    y_pad = (max(ys) - min(ys)) * .3 or max(ys) * .1 or 1
    fig3.update_layout(**PLOT, height=290, showlegend=False,
                       xaxis=dict(title="Inversión (€)", gridcolor="#eef2f0",
                                  range=[min(xs) - x_pad, max(xs) + x_pad]),
                       yaxis=dict(title="Retorno con ayuda (años)",
                                  gridcolor="#eef2f0",
                                  range=[min(ys) - y_pad, max(ys) + y_pad]))
    st.plotly_chart(fig3, width="stretch")
    st.caption("El tamaño del punto es la potencia (kWp).")

subc("Cada cifra sale del estudio guardado de cada granja: recurso PVGIS de su "
     "ubicación, autoconsumo hora a hora y economía con sus precios.")
