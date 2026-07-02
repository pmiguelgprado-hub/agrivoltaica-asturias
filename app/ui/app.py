"""Calculadora agrivoltaica ganadera — dashboard (It-9, rediseño dataviz).

Diseño según método dataviz: paleta categórica validada (CVD ΔE 25,0; el verde-aqua
2,8:1 de contraste se compensa con etiquetas visibles y vista de tabla en cada
gráfico), marcas finas, rejilla recesiva, un solo tono en escalas secuenciales,
divergente rojo-azul solo para polaridad (tornado), énfasis (serie gris de contexto)
para comparar con/sin ayuda. Núcleo de cálculo en app/core/, la UI solo presenta.
"""
from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from app.core.solar import MESES, produccion_fv, ubicacion, concejos
from app.core.agrivoltaic import evaluar_por_potencia
from app.core.economics import (evaluar_economia, consumo_granja,
                                DEGRADACION_ANUAL, INFLACION_ELECTRICIDAD)
from app.core.perfil import (simular_autoconsumo, matriz_generacion_horaria,
                             generacion_horaria_dia, perfil_carga_diaria,
                             DIAS_MES, HORAS_LUZ_MES)
from app.core.sensibilidad import tornado_van, dimensionado_recomendado
from app.core.confort import thi, clasifica_thi, ASTURIAS_VERANO_T, ASTURIAS_VERANO_RH
from app.core.informe import DatosInforme, informe_html
from app.core.impacto import impacto_agregado, GRANJAS_LECHE_CONCEJO
from app.core.importador import parse_consumo

st.set_page_config(page_title="Agrivoltaica ganadera asturiana", layout="wide")

# ---- tokens de diseño (paleta validada con validate_palette.js sobre blanco) ----
AZUL = "#2a78d6"       # consumo / cobertura / inversión (serie 1)
VERDE = "#1baf7a"      # ahorro / pasto / energía limpia (serie 2; relief: etiquetas+tabla)
NARANJA = "#eb6834"    # generación solar (serie 3)
ROJO = "#e34948"       # solo polaridad negativa (divergente), nunca serie
GRIS_SERIE = "#9aa4af"  # serie de contexto (énfasis)
TINTA = "#1b2733"      # texto principal
TINTA_2 = "#52616e"    # texto secundario
MUTED = "#8a939c"      # ejes y etiquetas menores
GRID = "#e7eaee"       # rejilla hairline
BASE = "#c3c9cf"       # línea de base / cero
AZUL_PISTA = "#cde2fb"   # pista del meter azul (mismo ramp, paso claro)
VERDE_PISTA = "#d3f0e4"  # pista del meter verde
PLOT = dict(paper_bgcolor="white", plot_bgcolor="white",
            font=dict(family="IBM Plex Sans, sans-serif", size=14, color=TINTA),
            margin=dict(l=10, r=10, t=42, b=10),
            hoverlabel=dict(bgcolor="white", bordercolor=GRID,
                            font=dict(family="IBM Plex Sans, sans-serif", color=TINTA)))
EJE_X = dict(showgrid=False, linecolor=BASE, tickcolor=BASE,
             tickfont=dict(color=MUTED, size=12))
EJE_Y = dict(gridcolor=GRID, gridwidth=1, zeroline=False, linecolor="rgba(0,0,0,0)",
             tickfont=dict(color=MUTED, size=12))
# Ramp secuencial de un solo tono (naranja, claro→oscuro) para magnitud
RAMP_NARANJA = [[0.0, "#fff5ef"], [0.35, "#f7b294"], [0.65, NARANJA], [1.0, "#63220a"]]

st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&display=swap');
      html, body, [class*="css"], [class*="st-"] { font-family: 'IBM Plex Sans', sans-serif; }
      .stApp { background: #ffffff; }
      .block-container { max-width: 1180px; padding-top: 1.6rem; }
      .dash-title { font-size: 1.9rem; font-weight: 700; color: #1b2733; letter-spacing: -.01em; }
      .dash-sub { color: #52616e; font-size: 1.02rem; margin-top: .15rem; }
      .kpi { background:#fff; border:1px solid #e7eaee; border-radius:.6rem;
             padding: .9rem 1rem; box-shadow:0 1px 2px rgba(27,39,51,.05); }
      .kpi-l { font-size:.78rem; font-weight:600; color:#52616e; letter-spacing:.02em; }
      .kpi-v { font-size:1.9rem; font-weight:600; color:#1b2733; line-height:1.15; margin-top:.15rem; }
      .kpi-u { font-size:.85rem; color:#8a939c; }
      .kpi-a { display:inline-block; width:2rem; height:4px; border-radius:2px; margin-bottom:.45rem; }
      .meter { margin: .4rem 0 1.0rem 0; }
      .meter-l { display:flex; justify-content:space-between; font-size:.95rem; color:#1b2733;
                 font-weight:500; margin-bottom:.3rem; }
      .meter-v { font-weight:600; }
      .meter-track { height:12px; border-radius:6px; overflow:hidden; }
      .meter-fill { height:100%; border-radius:6px; }
      .nota { color:#52616e; font-size:.95rem; }
      [data-testid="stSidebar"] { background:#f7f9fa; border-right:1px solid #e7eaee; }
      [data-testid="stSidebar"] .block-container { padding-top: 1rem; }
      [data-testid="stFileUploaderDropzoneInstructions"] { display:none; }
      [data-testid="stFileUploaderDropzone"] { padding:.5rem 1rem; }
      [data-testid="stMetricValue"] { font-size:1.5rem; }
      button[data-baseweb="tab"] { font-size:1.0rem; font-weight:600; }
    </style>
    """,
    unsafe_allow_html=True,
)


def es(n: float, dec: int = 0) -> str:
    """Número en formato español (miles con punto, decimales con coma)."""
    s = f"{n:,.{dec}f}"
    return s.replace(",", "·").replace(".", ",").replace("·", ".")


def kpi(col, color, label, value, unit=""):
    col.markdown(
        f'<div class="kpi"><span class="kpi-a" style="background:{color}"></span>'
        f'<div class="kpi-l">{label}</div>'
        f'<div class="kpi-v">{value}</div><div class="kpi-u">{unit}</div></div>',
        unsafe_allow_html=True)


def meter(col, etiqueta, pct, color, pista, detalle=""):
    """Ratio único contra su límite: meter con pista del mismo ramp (no un donut)."""
    ancho = max(0.0, min(100.0, pct))
    col.markdown(
        f'<div class="meter"><div class="meter-l"><span>{etiqueta}</span>'
        f'<span class="meter-v">{es(pct)} %</span></div>'
        f'<div class="meter-track" style="background:{pista}">'
        f'<div class="meter-fill" style="width:{ancho}%;background:{color}"></div></div>'
        f'<div class="nota">{detalle}</div></div>',
        unsafe_allow_html=True)


def tabla(titulo: str, filas: list[dict]):
    """Vista de tabla de un gráfico (canal accesible; los tooltips nunca son la única vía)."""
    with st.expander(titulo):
        st.dataframe(filas, width="stretch", hide_index=True)


# ===================== sidebar: todos los parámetros =====================
with st.sidebar:
    st.markdown("### Tu granja")
    concejo = st.selectbox("Concejo", concejos(), index=0)
    vacas = st.slider("Vacas", 5, 200, 40, step=5)
    up = st.file_uploader("Factura / CSV de consumo (opcional)", type=["csv", "txt"],
                          help="Con tus datos reales el cálculo usa tu consumo y tu curva horaria.")

    ubic = ubicacion(concejo)
    yield_kwp = produccion_fv(1.0, ubic).yield_kwh_kwp

    consumo_anual = consumo_granja(vacas)
    pesos_carga = None
    fuente_consumo = f"Consumo estimado: {es(consumo_anual)} kWh/año ({vacas} vacas)"
    if up is not None:
        try:
            imp = parse_consumo(up.getvalue().decode("utf-8", errors="ignore"))
            if imp.consumo_anual_kwh and imp.consumo_anual_kwh > 0:
                consumo_anual = imp.consumo_anual_kwh
                pesos_carga = imp.perfil_24h
                fuente_consumo = f"Consumo importado ({imp.fuente}): {es(consumo_anual)} kWh/año"
        except Exception:
            fuente_consumo = "No se pudo leer el archivo — usando la estimación por vacas"
    st.caption(fuente_consumo)

    st.markdown("### La instalación")
    sugerido = max(3, round(consumo_anual / yield_kwp))
    kwp = st.slider("Potencia FV (kWp)", 3, 100, int(min(sugerido, 100)), step=1)
    gcr = st.select_slider("Luz que llega al pasto",
                           options=[0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50],
                           value=0.35, format_func=lambda g: f"{int((1 - g) * 100)} %")
    bateria = st.slider("Batería (kWh)", 0, 30, 0, step=2,
                        help="0 = sin batería. Guarda el excedente del mediodía para el ordeño de la tarde.")

    st.markdown("### Economía")
    ayuda_pct = st.slider("Ayuda a la inversión (%)", 0, 65, 40, step=5,
                          help="Fondo perdido (modernización de explotaciones, hasta 65 %). La rentabilidad no depende de ella.")
    premium_pct = st.slider("Sobrecoste pérgola (%)", 30, 100, 60, step=5,
                            help="Cuánto encarece elevar la estructura a altura de vacuno. Es una asunción, por eso se ajusta.")
    with st.expander("Supuestos avanzados"):
        precio_compra = st.slider("Precio electricidad (€/kWh)", 0.10, 0.30, 0.18, step=0.01)
        precio_excedente = st.slider("Precio excedente (€/kWh)", 0.02, 0.12, 0.06, step=0.01)
        capex_base = st.slider("Coste base FV (€/kWp)", 800, 1400, 1000, step=50)
        tasa_pct = st.slider("Tasa de descuento (%)", 0.0, 8.0, 4.0, step=0.5)
        inflacion_pct = st.slider("Subida anual de la luz (%)", 0.0, 5.0,
                                  INFLACION_ELECTRICIDAD * 100, step=0.5)
    st.caption(f"Vida útil 25 años · degradación de módulos {DEGRADACION_ANUAL*100:.1f} %/año · "
               "recurso solar PVGIS v5.2 del concejo.")

# ===================== cálculo (núcleo en app/core) =====================
eco_kwargs = dict(precio_compra=precio_compra, precio_excedente=precio_excedente,
                  base_kwp=float(capex_base), premium=1 + premium_pct / 100,
                  tasa=tasa_pct / 100, inflacion_elec=inflacion_pct / 100)

ag = evaluar_por_potencia(kwp, gcr, ubic)
sc = simular_autoconsumo(kwp, consumo_anual, ubic, pesos_carga=pesos_carga,
                         bateria_kwh=float(bateria))
ec = evaluar_economia(kwp, ag.energia_anual_kwh, vacas, ayuda_frac=ayuda_pct / 100,
                      fraccion_autoconsumo_override=sc.fraccion_autoconsumo,
                      consumo_anual_override=consumo_anual, **eco_kwargs)
fc = ec.flujo_con_ayuda
fc_sin = ec.flujo_sin_ayuda
valor_thi = thi(ASTURIAS_VERANO_T, ASTURIAS_VERANO_RH)
prod = produccion_fv(kwp, ubic)

# ===================== cabecera + KPIs =====================
st.markdown('<div class="dash-title">Agrivoltaica ganadera · Asturias rural</div>'
            '<div class="dash-sub">Sol y pasto en la misma finca: placas elevadas sobre el prado, '
            'el ganado pasta (y se resguarda) debajo. Cálculo con recurso solar real de PVGIS '
            f'para {concejo}.</div>', unsafe_allow_html=True)
st.markdown("")

k1, k2, k3, k4, k5 = st.columns(5)
kpi(k1, VERDE, "Ahorro año 1", f"{es(ec.ahorro_anual_eur)} €", "en la factura eléctrica")
kpi(k2, AZUL, "Cubre tu consumo", f"{es(ec.cobertura_demanda * 100)} %", "de la demanda anual")
kpi(k3, AZUL, "Valor a 25 años (VAN)", f"{es(fc.van_eur)} €", "ya descontado el dinero en el tiempo")
kpi(k4, NARANJA, "Rentabilidad (TIR)",
    f"{es(fc.tir_frac * 100, 1)} %" if fc.tir_frac is not None else "—",
    "anual equivalente")
kpi(k5, NARANJA, "Se paga en", f"{es(ec.payback_con_ayuda_anios, 1)} años",
    f"con ayuda · sin ayuda {es(ec.payback_anios, 1)}")

st.markdown("")

# ===================== pestañas =====================
tab_energia, tab_economia, tab_suelo, tab_impacto, tab_informe = st.tabs(
    ["Energía", "Economía", "Suelo y ganado", "Impacto en el concejo", "Informe"])

# --------------------------------------------------- ENERGÍA
with tab_energia:
    m_a, m_b = st.columns(2)
    meter(m_a, "Cobertura de la demanda", ec.cobertura_demanda * 100, AZUL, AZUL_PISTA,
          "Parte de la electricidad de la granja que sale de tus placas.")
    detalle_ac = "Parte de lo generado que se usa en casa (el resto se compensa)."
    if bateria > 0:
        detalle_ac += f" La batería aporta {es(sc.aporte_bateria_kwh)} kWh/año."
    meter(m_b, "Autoconsumo directo", sc.fraccion_autoconsumo * 100, VERDE, VERDE_PISTA,
          detalle_ac)

    # ---- día medio: generación vs consumo (2 series -> leyenda; área 10 %) ----
    gen_dia = [sum(generacion_horaria_dia(prod.energia_mensual_kwh[m], DIAS_MES[m],
                   HORAS_LUZ_MES[m])[h] for m in range(12)) / 12 for h in range(24)]
    carga = perfil_carga_diaria(consumo_anual, pesos_carga)
    horas = list(range(24))
    curva = go.Figure()
    curva.add_scatter(x=horas, y=gen_dia, name="Generación solar", mode="lines",
                      line=dict(color=NARANJA, width=2, shape="spline"),
                      fill="tozeroy", fillcolor="rgba(235,104,52,.10)",
                      hovertemplate="%{x}h · genera %{y:.1f} kWh<extra></extra>")
    curva.add_scatter(x=horas, y=carga, name="Consumo de la granja", mode="lines",
                      line=dict(color=AZUL, width=2, shape="spline"),
                      hovertemplate="%{x}h · consume %{y:.1f} kWh<extra></extra>")
    curva.update_layout(height=320, xaxis=dict(title="Hora del día", dtick=3,
                        ticksuffix="h", **EJE_X), yaxis=dict(title="kWh por hora", **EJE_Y),
                        legend=dict(orientation="h", y=1.12, x=0),
                        title=dict(text="Día medio: el sol pega al mediodía; el ordeño, al alba y al ocaso",
                                   font=dict(size=15)), **PLOT)
    st.plotly_chart(curva, width="stretch")
    if bateria > 0:
        st.markdown(f'<p class="nota">La batería de {bateria} kWh guarda parte del excedente '
                    'del mediodía y lo devuelve en el ordeño de la tarde-noche.</p>',
                    unsafe_allow_html=True)

    c_mes, c_heat = st.columns(2)
    barras = go.Figure(go.Bar(x=MESES, y=[round(x) for x in prod.energia_mensual_kwh],
                              marker=dict(color=NARANJA), width=0.55,
                              hovertemplate="%{x} · %{y} kWh<extra></extra>"))
    barras.update_layout(height=320, barcornerradius=4,
                         xaxis=dict(categoryorder="array", categoryarray=MESES, **EJE_X),
                         yaxis=dict(title="kWh", **EJE_Y), showlegend=False,
                         title=dict(text="Energía generada por mes", font=dict(size=15)),
                         **PLOT)
    c_mes.plotly_chart(barras, width="stretch")

    M = matriz_generacion_horaria(kwp, ubic)
    heat = go.Figure(go.Heatmap(z=M, x=[f"{h}h" for h in range(24)], y=MESES,
                                colorscale=RAMP_NARANJA, xgap=2, ygap=2,
                                colorbar=dict(title="kWh", outlinewidth=0,
                                              tickfont=dict(color=MUTED)),
                                hovertemplate="%{y} · %{x} · %{z:.1f} kWh<extra></extra>"))
    heat.update_layout(height=320, yaxis=dict(autorange="reversed", **{**EJE_Y, "gridcolor": "rgba(0,0,0,0)"}),
                       xaxis=EJE_X,
                       title=dict(text="Firma solar (hora × mes)", font=dict(size=15)), **PLOT)
    c_heat.plotly_chart(heat, width="stretch")

    tabla("Ver los datos mensuales en tabla", [
        {"Mes": MESES[m], "Generación (kWh)": round(prod.energia_mensual_kwh[m]),
         "Irradiación en plano (kWh/m²)": round(ubic.poa_mensual[m], 1)}
        for m in range(12)])

# --------------------------------------------------- ECONOMÍA
with tab_economia:
    e1, e2, e3, e4 = st.columns(4)
    kpi(e1, AZUL, "Inversión", f"{es(ec.capex_eur)} €",
        f"ayuda {es(ec.ayuda_eur)} € · pagas {es(ec.capex_eur - ec.ayuda_eur)} €")
    kpi(e2, VERDE, "Coste de tu kWh (LCOE)", f"{es(ec.lcoe_eur_kwh, 3)} €",
        f"la red te lo vende a {es(precio_compra, 2)} €")
    kpi(e3, AZUL, "Retorno descontado",
        f"{es(fc.payback_descontado_anios, 1)} años" if fc.payback_descontado_anios else "> 25 años",
        "contando el valor del dinero")
    kpi(e4, NARANJA, "VAN sin ninguna ayuda", f"{es(fc_sin.van_eur)} €",
        "la ayuda es un extra, no el cimiento")

    st.markdown("")

    # ---- flujo de caja acumulado: énfasis (con ayuda) + contexto (sin ayuda) ----
    anios = list(range(len(fc.acumulado_eur)))
    flujo_fig = go.Figure()
    flujo_fig.add_scatter(x=anios, y=fc_sin.acumulado_eur, name="Sin ninguna ayuda",
                          mode="lines", line=dict(color=GRIS_SERIE, width=2),
                          hovertemplate="año %{x} · %{y:,.0f} €<extra>sin ayuda</extra>")
    flujo_fig.add_scatter(x=anios, y=fc.acumulado_eur, name=f"Con ayuda del {ayuda_pct} %",
                          mode="lines", line=dict(color=AZUL, width=2),
                          hovertemplate="año %{x} · %{y:,.0f} €<extra>con ayuda</extra>")
    flujo_fig.add_hline(y=0, line=dict(color=BASE, width=1))
    # marcador y etiqueta solo en el punto que importa: el año de recuperación
    if fc.payback_descontado_anios:
        x_pb = ec.payback_con_ayuda_anios
        flujo_fig.add_scatter(x=[x_pb], y=[0], mode="markers", showlegend=False,
                              marker=dict(size=10, color=AZUL,
                                          line=dict(color="white", width=2)),
                              hoverinfo="skip")
        flujo_fig.add_annotation(x=x_pb, y=0, text=f"recuperada en {es(x_pb, 1)} años",
                                 showarrow=False, yshift=18, font=dict(size=13, color=TINTA))
    flujo_fig.update_layout(height=360, xaxis=dict(title="Año", dtick=5, **EJE_X),
                            yaxis=dict(title="€ acumulados", **EJE_Y),
                            legend=dict(orientation="h", y=1.12, x=0),
                            title=dict(text="La inversión, año a año (con degradación de placas y subida de la luz)",
                                       font=dict(size=15)), **PLOT)
    st.plotly_chart(flujo_fig, width="stretch")
    st.markdown('<p class="nota">El excedente se compensa con el tope legal del RD 244/2019: '
                'nunca por encima del valor de la energía que compras a la red. Por eso '
                'sobredimensionar no sale a cuenta.</p>', unsafe_allow_html=True)

    col_torn, col_dim = st.columns(2)

    # ---- tornado de sensibilidad: polaridad -> divergente rojo/azul sobre el VAN base ----
    vs = tornado_van(kwp, ag.energia_anual_kwh, vacas,
                     fraccion_autoconsumo=sc.fraccion_autoconsumo,
                     consumo_anual_kwh=consumo_anual, ayuda_frac=ayuda_pct / 100,
                     **eco_kwargs)
    base_van = fc.van_eur
    nombres = [v.nombre for v in vs][::-1]
    torn = go.Figure()
    torn.add_bar(y=nombres, x=[min(v.van_pesimista - base_van, 0) for v in vs][::-1],
                 base=base_van, orientation="h", name="Si va mal", marker=dict(color=ROJO),
                 width=0.5, customdata=[v.etiqueta_pesimista for v in vs][::-1],
                 hovertemplate="%{y} en %{customdata} · VAN %{x:,.0f} €<extra></extra>")
    torn.add_bar(y=nombres, x=[max(v.van_optimista - base_van, 0) for v in vs][::-1],
                 base=base_van, orientation="h", name="Si va bien", marker=dict(color=AZUL),
                 width=0.5, customdata=[v.etiqueta_optimista for v in vs][::-1],
                 hovertemplate="%{y} en %{customdata} · VAN %{x:,.0f} €<extra></extra>")
    torn.add_vline(x=base_van, line=dict(color=BASE, width=1))
    torn.add_vline(x=0, line=dict(color=MUTED, width=1))
    torn.add_annotation(x=0, y=len(vs) - 0.3, text="VAN 0 (ni gana ni pierde)",
                        showarrow=False, xshift=6, xanchor="left",
                        font=dict(size=12, color=TINTA_2))
    torn.update_layout(height=360, barmode="overlay", barcornerradius=4,
                       xaxis=dict(title="VAN a 25 años (€)",
                                  **{**EJE_X, "showgrid": True, "gridcolor": GRID}),
                       yaxis=dict(tickfont=dict(color=TINTA, size=13)),
                       legend=dict(orientation="h", y=-0.28, x=0),
                       title=dict(text="Qué mueve el resultado (cada supuesto a su extremo)",
                                  font=dict(size=15)), **PLOT)
    col_torn.plotly_chart(torn, width="stretch")

    # ---- dimensionado: curva VAN vs potencia, con el óptimo marcado ----
    dim = dimensionado_recomendado(consumo_anual, vacas, ubic, ayuda_frac=ayuda_pct / 100,
                                   kwp_min=3, kwp_max=min(100, max(60, kwp + 20)),
                                   **eco_kwargs)
    xs = [p.kwp for p in dim.curva]
    ys = [p.van_eur for p in dim.curva]
    dfig = go.Figure()
    dfig.add_scatter(x=xs, y=ys, mode="lines", name="VAN según potencia",
                     line=dict(color=AZUL, width=2), showlegend=False,
                     hovertemplate="%{x:.0f} kWp · VAN %{y:,.0f} €<extra></extra>")
    dfig.add_hline(y=0, line=dict(color=BASE, width=1))
    dfig.add_scatter(x=[dim.kwp_recomendado], y=[dim.van_maximo_eur], mode="markers",
                     showlegend=False, marker=dict(size=11, color=AZUL,
                                                   line=dict(color="white", width=2)),
                     hovertemplate="óptimo %{x:.0f} kWp<extra></extra>")
    dfig.add_annotation(x=dim.kwp_recomendado, y=dim.van_maximo_eur,
                        text=f"óptimo: {es(dim.kwp_recomendado)} kWp", showarrow=False,
                        yshift=16, font=dict(size=13, color=TINTA))
    van_actual = next((p.van_eur for p in dim.curva if p.kwp == kwp), None)
    if van_actual is not None and abs(kwp - dim.kwp_recomendado) >= 1:
        dfig.add_scatter(x=[kwp], y=[van_actual], mode="markers", showlegend=False,
                         marker=dict(size=11, color=NARANJA,
                                     line=dict(color="white", width=2)),
                         hovertemplate="tu elección %{x:.0f} kWp<extra></extra>")
        dfig.add_annotation(x=kwp, y=van_actual, text="tu elección", showarrow=False,
                            yshift=-18, font=dict(size=13, color=TINTA_2))
    dfig.update_layout(height=360, xaxis=dict(title="Potencia (kWp)", **EJE_X),
                       yaxis=dict(title="VAN a 25 años (€)", **EJE_Y),
                       title=dict(text="Cuánta potencia conviene poner", font=dict(size=15)),
                       **PLOT)
    col_dim.plotly_chart(dfig, width="stretch")
    if abs(kwp - dim.kwp_recomendado) >= 3:
        st.info(f"Para este consumo, el óptimo económico son {es(dim.kwp_recomendado)} kWp "
                f"(VAN {es(dim.van_maximo_eur)} €). Tienes {es(kwp)} kWp seleccionados.")

    tabla("Ver el flujo de caja año a año", [
        {"Año": t, "Flujo con ayuda (€)": round(fc.flujo_eur[t]),
         "Acumulado con ayuda (€)": round(fc.acumulado_eur[t]),
         "Acumulado sin ayuda (€)": round(fc_sin.acumulado_eur[t])}
        for t in anios])
    tabla("Ver la sensibilidad en tabla", [
        {"Variable": v.nombre, "Extremo pesimista": v.etiqueta_pesimista,
         "VAN pesimista (€)": round(v.van_pesimista),
         "Extremo optimista": v.etiqueta_optimista,
         "VAN optimista (€)": round(v.van_optimista)} for v in vs])

# --------------------------------------------------- SUELO Y GANADO
with tab_suelo:
    s1, s2 = st.columns([3, 2])
    with s1:
        luz = ag.transmitancia_pasto * 100
        land = go.Figure()
        land.add_bar(y=["Franja con placas"], x=[luz], orientation="h",
                     name="Pasto con luz",
                     marker=dict(color=VERDE, line=dict(color="white", width=2)),
                     width=0.5, text=[f"{es(luz)} % luz"], textposition="inside",
                     insidetextfont=dict(color="white", size=14),
                     hovertemplate="luz al pasto %{x:.0f} %<extra></extra>")
        land.add_bar(y=["Franja con placas"], x=[100 - luz], orientation="h",
                     name="Sombra de placa",
                     marker=dict(color=NARANJA, line=dict(color="white", width=2)),
                     width=0.5, hovertemplate="sombra %{x:.0f} %<extra></extra>")
        land.update_layout(barmode="stack", bargap=0.3, height=200, barcornerradius=4,
                           xaxis=dict(range=[0, 100], ticksuffix=" %", **EJE_X),
                           yaxis=dict(showticklabels=False),
                           legend=dict(orientation="h", y=-0.35, x=0),
                           title=dict(text="Reparto de luz en la franja con placas",
                                      font=dict(size=15)), **PLOT)
        st.plotly_chart(land, width="stretch")
        st.markdown(
            f'<p class="nota">Solo se ocupa un parche de <b>{es(ag.area_terreno_m2)} m²</b> '
            'del prado; el resto de la finca no cambia. Dentro de la franja, el pasto '
            f'recibe el {es(luz)} % de la luz — y en el clima atlántico el pasto casi '
            'nunca anda escaso de luz, sino de abrigo.</p>', unsafe_allow_html=True)
    with s2:
        kpi(s2, VERDE, "Doble uso del suelo (LER)", f"{es(ag.ler, 2)}×",
            "produce más que separar energía y pasto")
        st.markdown("")
        kpi(s2, AZUL, "Prado ocupado", f"{es(ag.area_terreno_m2)} m²",
            f"para {es(kwp)} kWp elevados")

    st.markdown("")
    t1, t2 = st.columns([2, 3])
    with t1:
        gauge = go.Figure(go.Indicator(
            mode="gauge+number", value=valor_thi,
            number=dict(font=dict(size=34, color=TINTA, family="IBM Plex Sans"),
                        valueformat=".0f"),
            gauge=dict(
                axis=dict(range=[50, 100], tickwidth=1, tickcolor=MUTED,
                          tickfont=dict(color=MUTED, size=11)),
                bar=dict(color=TINTA, thickness=.16),
                borderwidth=0,
                steps=[dict(range=[50, 68], color="#daf1da"),
                       dict(range=[68, 72], color="#fdeecd"),
                       dict(range=[72, 80], color="#fbdccc"),
                       dict(range=[80, 100], color="#f6d2d2")])))
        gauge.update_layout(height=260, title=dict(
            text="Estrés térmico (THI)", x=.5, font=dict(size=15, color=TINTA)),
            **PLOT)
        st.plotly_chart(gauge, width="stretch")
    with t2:
        st.markdown(
            f'<p class="nota" style="font-size:1.02rem; padding-top:2.2rem">'
            f'En un día cálido-húmedo del verano asturiano el THI ronda <b>{es(valor_thi)}</b> '
            f'(estrés <b>{clasifica_thi(valor_thi)}</b>): aquí el calor no es el problema crónico '
            'que es en el sur. El beneficio real de la placa elevada en la cornisa cantábrica es '
            'el <b>refugio de lluvia y viento</b> — el ganado tiene techo en un clima con más de '
            '150 días de lluvia al año — y quitar picos puntuales de bochorno. Ese es el ángulo '
            'de frontera del proyecto: la agrivoltaica española se ha pensado para el sur seco; '
            'esta está pensada para la Asturias húmeda.</p>', unsafe_allow_html=True)

    tabla("Ver la escala THI en tabla", [
        {"THI": "menos de 68", "Nivel": "sin estrés"},
        {"THI": "68 – 71", "Nivel": "leve"},
        {"THI": "72 – 79", "Nivel": "moderado"},
        {"THI": "80 o más", "Nivel": "severo"},
        {"THI": f"Asturias verano ≈ {es(valor_thi)}", "Nivel": clasifica_thi(valor_thi)}])

# --------------------------------------------------- IMPACTO
imp_obj = None
adopcion = 10
with tab_impacto:
    if concejo in GRANJAS_LECHE_CONCEJO:
        n_granjas = GRANJAS_LECHE_CONCEJO[concejo]
        adopcion = st.slider(
            f"Escenario de adopción en {concejo} (% de ~{n_granjas} granjas de leche)",
            5, 100, 10, step=5)
        imp_obj = impacto_agregado(ag.energia_anual_kwh, ec.ahorro_anual_eur,
                                   n_granjas, adopcion / 100)
        i1, i2, i3 = st.columns(3)
        kpi(i1, VERDE, "Energía limpia", f"{es(imp_obj.energia_limpia_anual_kwh / 1000)}",
            "MWh al año")
        kpi(i2, AZUL, "CO₂ evitado", f"{es(imp_obj.co2_evitado_t_anio)}", "toneladas al año")
        kpi(i3, NARANJA, "Queda en el concejo", f"{es(imp_obj.ahorro_agregado_eur_anio)} €",
            "al año, en las granjas")
        st.markdown(
            f'<p class="nota">Si {es(imp_obj.granjas_adoptan)} de las {n_granjas} explotaciones '
            f'de leche de {concejo} adoptaran el sistema, ese sería el efecto agregado. Es un '
            'escenario transparente, no una promesa: el número de granjas es el dato oficial y '
            'el porcentaje lo eliges tú. El efecto que no sale en la tabla es el que más '
            'importa: una granja con la factura eléctrica a raya es una granja que un hijo '
            'puede querer heredar — relevo generacional, que es exactamente el reto de la '
            'convocatoria.</p>', unsafe_allow_html=True)
    else:
        st.markdown(f'<p class="nota">Para {concejo} no hay censo de granjas verificado; '
                    'el escenario de impacto agregado se muestra con Tineo (dato oficial).</p>',
                    unsafe_allow_html=True)

# --------------------------------------------------- INFORME
with tab_informe:
    st.markdown(
        '<p class="nota">El informe recoge este escenario completo (energía, economía a 25 '
        'años, suelo, ganado, impacto y marco legal con fuentes oficiales) en una hoja '
        'imprimible con letra grande, pensada para llevar al banco, a la cooperativa o a la '
        'mesa de la cocina.</p>', unsafe_allow_html=True)
    _datos = DatosInforme(
        vacas=int(vacas), kwp=float(kwp), gcr=float(gcr), ubicacion=ubic.nombre,
        energia_anual_kwh=ag.energia_anual_kwh, yield_kwh_kwp=yield_kwp,
        area_m2=ag.area_terreno_m2, luz_pasto_pct=ag.transmitancia_pasto * 100, ler=ag.ler,
        consumo_anual_kwh=ec.consumo_anual_kwh, autoconsumo_pct=sc.fraccion_autoconsumo * 100,
        cobertura_pct=ec.cobertura_demanda * 100, ahorro_anual_eur=ec.ahorro_anual_eur,
        capex_eur=ec.capex_eur, payback_anios=ec.payback_anios,
        payback_ayuda_anios=ec.payback_con_ayuda_anios, lcoe_eur_kwh=ec.lcoe_eur_kwh,
        thi=valor_thi, thi_nivel=clasifica_thi(valor_thi),
        impacto_granjas=int(imp_obj.granjas_adoptan) if imp_obj else 0,
        impacto_mwh=(imp_obj.energia_limpia_anual_kwh / 1000) if imp_obj else 0,
        impacto_co2_t=imp_obj.co2_evitado_t_anio if imp_obj else 0,
        impacto_ahorro_eur=imp_obj.ahorro_agregado_eur_anio if imp_obj else 0,
        impacto_concejo=concejo,
        van_eur=fc.van_eur,
        tir_pct=(fc.tir_frac * 100) if fc.tir_frac is not None else None,
        payback_descontado_anios=fc.payback_descontado_anios,
        van_sin_ayuda_eur=fc_sin.van_eur,
        bateria_kwh=float(bateria),
    )
    st.download_button("Descargar informe (HTML)", data=informe_html(_datos),
                       file_name=f"informe_agrivoltaica_{int(vacas)}vacas_{int(kwp)}kWp.html",
                       mime="text/html")
