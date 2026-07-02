"""Calculadora agrivoltaica ganadera — dashboard visual (It-10, estilo REE/Power BI).

Menos prosa, más visualización y personalización: banda hero con la finca dibujada
(SVG paramétrico), Sankey de flujos de energía, comparativa de concejos con énfasis,
presets de granja y botón de "usar el óptimo". Método dataviz: paleta categórica
validada (CVD ΔE 25,0; el verde 2,8:1 se alivia con etiquetas visibles y vista de
tabla), marcas finas, rejilla recesiva, secuencial de un tono, divergente solo para
polaridad. Núcleo de cálculo en app/core/, la UI solo presenta.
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
TINTA = "#1b2733"
TINTA_2 = "#52616e"
MUTED = "#8a939c"
GRID = "#e7eaee"
BASE = "#c3c9cf"
AZUL_PISTA = "#cde2fb"
VERDE_PISTA = "#d3f0e4"
PLOT = dict(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="IBM Plex Sans, sans-serif", size=14, color=TINTA),
            margin=dict(l=10, r=10, t=42, b=10),
            hoverlabel=dict(bgcolor="white", bordercolor=GRID,
                            font=dict(family="IBM Plex Sans, sans-serif", color=TINTA)))
EJE_X = dict(showgrid=False, linecolor=BASE, tickcolor=BASE,
             tickfont=dict(color=MUTED, size=12))
EJE_Y = dict(gridcolor=GRID, gridwidth=1, zeroline=False, linecolor="rgba(0,0,0,0)",
             tickfont=dict(color=MUTED, size=12))
RAMP_NARANJA = [[0.0, "#fff5ef"], [0.35, "#f7b294"], [0.65, NARANJA], [1.0, "#63220a"]]


def rgba(hexcolor: str, alpha: float) -> str:
    h = hexcolor.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{alpha})"


st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&display=swap');
      html, body, [class*="css"], [class*="st-"] { font-family: 'IBM Plex Sans', sans-serif; }
      .stApp { background: #ffffff; }
      .block-container { max-width: 1180px; padding-top: 1.2rem; }
      .hero { display:grid; grid-template-columns: 1fr 400px; gap:1.2rem; align-items:center;
              background:linear-gradient(120deg,#f2f9f5 0%,#eef5fc 100%);
              border:1px solid #e7eaee; border-radius:.9rem; padding:1.3rem 1.6rem; }
      @media (max-width: 900px) { .hero { grid-template-columns: 1fr; } }
      .hero-k { font-size:1.02rem; font-weight:600; color:#52616e; }
      .hero-v { font-size:3.1rem; font-weight:700; color:#1b2733; line-height:1.05;
                letter-spacing:-.01em; margin:.2rem 0 .1rem 0; }
      .hero-v span { font-size:1.15rem; font-weight:500; color:#52616e; letter-spacing:0; }
      .hero-s { color:#52616e; font-size:.98rem; }
      .kpi { background:#fff; border:1px solid #e7eaee; border-radius:.6rem;
             padding:.85rem 1rem; box-shadow:0 1px 2px rgba(27,39,51,.05); }
      .kpi-l { font-size:.78rem; font-weight:600; color:#52616e; letter-spacing:.02em; }
      .kpi-v { font-size:1.8rem; font-weight:600; color:#1b2733; line-height:1.15; margin-top:.15rem; }
      .kpi-u { font-size:.85rem; color:#8a939c; }
      .kpi-a { display:inline-block; width:2rem; height:4px; border-radius:2px; margin-bottom:.4rem; }
      .meter { margin:.4rem 0 .9rem 0; }
      .meter-l { display:flex; justify-content:space-between; font-size:.95rem; color:#1b2733;
                 font-weight:500; margin-bottom:.3rem; }
      .meter-v { font-weight:600; }
      .meter-track { height:12px; border-radius:6px; overflow:hidden; }
      .meter-fill { height:100%; border-radius:6px; }
      .nota { color:#52616e; font-size:.92rem; }
      [data-testid="stSidebar"] { background:#f7f9fa; border-right:1px solid #e7eaee; }
      [data-testid="stSidebar"] .block-container { padding-top:1rem; }
      [data-testid="stFileUploaderDropzoneInstructions"] { display:none; }
      [data-testid="stFileUploaderDropzone"] { padding:.5rem 1rem; }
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


def meter(col, etiqueta, pct, color, pista):
    """Ratio único contra su límite: meter con pista del mismo ramp (no un donut)."""
    ancho = max(0.0, min(100.0, pct))
    col.markdown(
        f'<div class="meter"><div class="meter-l"><span>{etiqueta}</span>'
        f'<span class="meter-v">{es(pct)} %</span></div>'
        f'<div class="meter-track" style="background:{pista}">'
        f'<div class="meter-fill" style="width:{ancho}%;background:{color}"></div></div></div>',
        unsafe_allow_html=True)


def tabla(titulo: str, filas: list[dict]):
    """Vista de tabla de un gráfico (canal accesible; el tooltip nunca es la única vía)."""
    with st.expander(titulo):
        st.dataframe(filas, width="stretch", hide_index=True)


def svg_finca(kwp: float, gcr: float, area_m2: float, bateria_kwh: float,
              vacas: int) -> str:
    """Dibujo esquemático de la finca: pérgola FV sobre pasto con el ganado debajo.

    Paramétrico: nº de placas ~ potencia, hueco entre placas ~ luz al pasto,
    batería si la hay. Decorativo-informativo, no un gráfico de datos.
    """
    n_placas = max(3, min(8, round(kwp / 6)))
    n_vacas = max(2, min(4, round(vacas / 25)))
    ancho, alto = 400, 210
    suelo_y = 168
    # reparto horizontal: placas y huecos proporcionales al GCR
    zona_x0, zona_x1 = 26, ancho - 26
    paso = (zona_x1 - zona_x0) / n_placas
    w_placa = paso * min(0.92, max(0.35, gcr / 0.55))
    placas, rayos = [], []
    for i in range(n_placas):
        x0 = zona_x0 + i * paso + (paso - w_placa) / 2
        x1 = x0 + w_placa
        y0, y1 = 74, 64   # placa inclinada al sur
        placas.append(
            f'<polygon points="{x0:.0f},{y0} {x1:.0f},{y1} {x1:.0f},{y1+6} {x0:.0f},{y0+6}" '
            f'fill="#27476e"/>'
            f'<line x1="{(x0+x1)/2:.0f}" y1="{y0+6}" x2="{(x0+x1)/2:.0f}" y2="{suelo_y}" '
            f'stroke="#8a939c" stroke-width="3"/>')
        if i < n_placas - 1:   # luz que entra por el hueco
            hx0 = x1
            hx1 = zona_x0 + (i + 1) * paso + (paso - w_placa) / 2
            margen = (hx1 - hx0) * 0.22
            rayos.append(
                f'<polygon points="{hx0+margen:.0f},66 {hx1-margen:.0f},64 '
                f'{hx1-margen+14:.0f},{suelo_y} {hx0+margen+10:.0f},{suelo_y}" '
                f'fill="rgba(250,200,80,.16)"/>')
    vacas_svg = []
    for i in range(n_vacas):
        cx = 70 + i * (260 / max(1, n_vacas - 1) if n_vacas > 1 else 1)
        vacas_svg.append(
            f'<g transform="translate({cx:.0f},{suelo_y - 18})">'
            f'<ellipse cx="0" cy="0" rx="17" ry="10" fill="#f6f3ee" stroke="#b9b2a6"/>'
            f'<circle cx="15" cy="-6" r="6" fill="#f6f3ee" stroke="#b9b2a6"/>'
            f'<ellipse cx="-5" cy="-2" rx="6" ry="4" fill="#6b7280"/>'
            f'<line x1="-9" y1="9" x2="-9" y2="17" stroke="#b9b2a6" stroke-width="2.5"/>'
            f'<line x1="8" y1="9" x2="8" y2="17" stroke="#b9b2a6" stroke-width="2.5"/></g>')
    bat = ""
    if bateria_kwh > 0:
        bat = (f'<g transform="translate({ancho-52},{suelo_y-30})">'
               f'<rect x="0" y="0" width="26" height="30" rx="4" fill="#fff" '
               f'stroke="{AZUL}" stroke-width="2"/>'
               f'<polygon points="15,5 8,17 13,17 11,26 19,13 14,13" fill="{AZUL}"/></g>')
    return f"""<svg viewBox="0 0 {ancho} {alto}" role="img"
     aria-label="Esquema de la finca: placas elevadas sobre el pasto con el ganado debajo">
  <defs><linearGradient id="cielo" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#dceefb"/><stop offset="1" stop-color="#ffffff"/>
  </linearGradient></defs>
  <rect width="{ancho}" height="{suelo_y}" fill="url(#cielo)"/>
  <circle cx="356" cy="34" r="16" fill="#f7c948"/>
  <g stroke="#f7c948" stroke-width="2.5">
    <line x1="356" y1="8" x2="356" y2="14"/><line x1="332" y1="34" x2="326" y2="34"/>
    <line x1="339" y1="17" x2="335" y2="13"/><line x1="373" y1="17" x2="377" y2="13"/></g>
  <rect y="{suelo_y}" width="{ancho}" height="{alto - suelo_y}" fill="#8fce9e"/>
  <rect y="{suelo_y}" width="{ancho}" height="6" fill="#79bd8a"/>
  {''.join(rayos)}{''.join(placas)}{''.join(vacas_svg)}{bat}
</svg>"""


# ===================== sidebar: parámetros =====================
PRESETS_GRANJA = {"Pequeña · 20 vacas": 20, "Mediana · 40 vacas": 40, "Grande · 80 vacas": 80}
if "vacas" not in st.session_state:
    st.session_state.vacas = 40


def _aplicar_preset():
    p = st.session_state.get("preset_granja")
    if p:
        st.session_state.vacas = PRESETS_GRANJA[p]


with st.sidebar:
    st.markdown("### Tu granja")
    nombre_granja = st.text_input("Nombre de la granja (opcional)", value="",
                                  placeholder="Casería La Braña")
    concejo = st.selectbox("Concejo", concejos(), index=0)
    st.pills("Empieza con un tamaño", list(PRESETS_GRANJA), key="preset_granja",
             on_change=_aplicar_preset)
    vacas = st.slider("Vacas", 5, 200, key="vacas", step=5)
    up = st.file_uploader("Factura / CSV de consumo (opcional)", type=["csv", "txt"],
                          help="Con tus datos reales el cálculo usa tu consumo y tu curva horaria.")

    ubic = ubicacion(concejo)
    yield_kwp = produccion_fv(1.0, ubic).yield_kwh_kwp

    consumo_anual = consumo_granja(vacas)
    pesos_carga = None
    fuente_consumo = f"Consumo estimado: {es(consumo_anual)} kWh/año"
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
    if "kwp" not in st.session_state:
        st.session_state.kwp = int(min(sugerido, 100))
    kwp = st.slider("Potencia FV (kWp)", 3, 100, key="kwp", step=1)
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
    st.caption(f"Vida útil 25 años · degradación {DEGRADACION_ANUAL*100:.1f} %/año · "
               "recurso solar PVGIS v5.2.")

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

# ===================== banda hero personalizada =====================
quien = nombre_granja.strip() or f"Tu granja de {vacas} vacas"
detalle_bat = f" · batería de {bateria} kWh" if bateria > 0 else ""
st.markdown(
    f"""<div class="hero"><div>
      <div class="hero-k">{quien} · {concejo} (Asturias)</div>
      <div class="hero-v">{es(ec.ahorro_anual_eur)} € <span>de ahorro el primer año</span></div>
      <div class="hero-s">{es(kwp)} kWp elevados sobre {es(ag.area_terreno_m2)} m² de prado ·
      el pasto conserva el {es(ag.transmitancia_pasto * 100)} % de la luz{detalle_bat}</div>
    </div><div>{svg_finca(kwp, gcr, ag.area_terreno_m2, bateria, int(vacas))}</div></div>""",
    unsafe_allow_html=True)
st.markdown("")

k1, k2, k3, k4 = st.columns(4)
kpi(k1, AZUL, "Cubre tu consumo", f"{es(ec.cobertura_demanda * 100)} %", "de la demanda anual")
kpi(k2, AZUL, "Valor a 25 años (VAN)", f"{es(fc.van_eur)} €", "descontado el valor del dinero")
kpi(k3, NARANJA, "Rentabilidad (TIR)",
    f"{es(fc.tir_frac * 100, 1)} %" if fc.tir_frac is not None else "—", "anual equivalente")
kpi(k4, NARANJA, "Se paga en", f"{es(ec.payback_con_ayuda_anios, 1)} años",
    f"con ayuda · sin ayuda {es(ec.payback_anios, 1)}")
st.markdown("")

# ===================== pestañas =====================
tab_energia, tab_economia, tab_suelo, tab_impacto, tab_informe = st.tabs(
    ["Energía", "Economía", "Suelo y ganado", "Impacto en el concejo", "Informe"])

# --------------------------------------------------- ENERGÍA
with tab_energia:
    m_a, m_b = st.columns(2)
    meter(m_a, "Cobertura de la demanda", ec.cobertura_demanda * 100, AZUL, AZUL_PISTA)
    meter(m_b, "Autoconsumo de lo generado", sc.fraccion_autoconsumo * 100, VERDE, VERDE_PISTA)

    c_sankey, c_conc = st.columns([3, 2])

    # ---- Sankey: a dónde va cada kWh (estilo balance eléctrico REE) ----
    directo = sc.autoconsumida_kwh - sc.aporte_bateria_kwh
    compra_red = max(consumo_anual - sc.autoconsumida_kwh, 0.0)
    nodos = ["Placas", "Granja", "Red eléctrica"]
    node_color = [NARANJA, VERDE, AZUL]
    fuentes = [0, 0, 2]
    destinos = [1, 2, 1]
    valores = [directo, sc.excedente_kwh, compra_red]
    link_color = [rgba(NARANJA, .35), rgba(NARANJA, .18), rgba(AZUL, .30)]
    if bateria > 0:
        nodos += ["Batería", "Pérdidas"]
        node_color += [AZUL_PISTA, GRIS_SERIE]
        cargada = sc.aporte_bateria_kwh + sc.perdidas_bateria_kwh
        fuentes += [0, 3, 3]
        destinos += [3, 1, 4]
        valores += [cargada, sc.aporte_bateria_kwh, sc.perdidas_bateria_kwh]
        link_color += [rgba(NARANJA, .25), rgba(AZUL, .25), rgba("#9aa4af", .30)]
    sank = go.Figure(go.Sankey(
        arrangement="snap",
        node=dict(label=nodos, color=node_color, pad=22, thickness=16,
                  line=dict(color="white", width=2),
                  hovertemplate="%{label}<extra></extra>"),
        link=dict(source=fuentes, target=destinos,
                  value=[max(v, 0.001) for v in valores], color=link_color,
                  hovertemplate="%{source.label} → %{target.label}<br>"
                                "%{value:,.0f} kWh/año<extra></extra>")))
    sank.update_layout(height=320, title=dict(text="A dónde va cada kWh (año tipo)",
                                              font=dict(size=15)), **PLOT)
    c_sankey.plotly_chart(sank, width="stretch")

    # ---- tu concejo frente a los demás (énfasis: el tuyo en color, resto gris) ----
    lista = concejos()
    yields = [produccion_fv(1.0, ubicacion(c)).yield_kwh_kwp for c in lista]
    orden = sorted(zip(lista, yields), key=lambda t: t[1])
    cy = [c for c, _ in orden]
    vy = [v for _, v in orden]
    col_bar = [NARANJA if c == concejo else "#d7dde2" for c in cy]
    texto = [f"{es(v)} kWh/kWp" if c == concejo else "" for c, v in orden]
    comp = go.Figure(go.Bar(y=cy, x=vy, orientation="h",
                            marker=dict(color=col_bar), width=0.55, text=texto,
                            textposition="inside", insidetextanchor="end",
                            textfont=dict(color="white", size=12),
                            hovertemplate="%{y} · %{x:,.0f} kWh por kWp<extra></extra>"))
    comp.update_layout(height=320, barcornerradius=4, showlegend=False,
                       xaxis=dict(title="Producción por kWp instalado",
                                  range=[0, max(vy) * 1.08], **EJE_X),
                       yaxis=dict(tickfont=dict(color=TINTA, size=13)),
                       title=dict(text="Tu concejo, comparado", font=dict(size=15)), **PLOT)
    c_conc.plotly_chart(comp, width="stretch")

    # ---- día medio: generación vs consumo ----
    gen_dia = [sum(generacion_horaria_dia(prod.energia_mensual_kwh[m], DIAS_MES[m],
                   HORAS_LUZ_MES[m])[h] for m in range(12)) / 12 for h in range(24)]
    carga = perfil_carga_diaria(consumo_anual, pesos_carga)
    horas = list(range(24))
    curva = go.Figure()
    curva.add_scatter(x=horas, y=gen_dia, name="Generación solar", mode="lines",
                      line=dict(color=NARANJA, width=2, shape="spline"),
                      fill="tozeroy", fillcolor=rgba(NARANJA, .10),
                      hovertemplate="%{x}h · genera %{y:.1f} kWh<extra></extra>")
    curva.add_scatter(x=horas, y=carga, name="Consumo de la granja", mode="lines",
                      line=dict(color=AZUL, width=2, shape="spline"),
                      hovertemplate="%{x}h · consume %{y:.1f} kWh<extra></extra>")
    curva.update_layout(height=300, xaxis=dict(title="Hora del día", dtick=3,
                        ticksuffix="h", **EJE_X), yaxis=dict(title="kWh por hora", **EJE_Y),
                        legend=dict(orientation="h", y=1.14, x=0),
                        title=dict(text="Día medio: sol al mediodía, ordeño al alba y al ocaso",
                                   font=dict(size=15)), **PLOT)
    st.plotly_chart(curva, width="stretch")

    c_mes, c_heat = st.columns(2)
    barras = go.Figure(go.Bar(x=MESES, y=[round(x) for x in prod.energia_mensual_kwh],
                              marker=dict(color=NARANJA), width=0.55,
                              hovertemplate="%{x} · %{y} kWh<extra></extra>"))
    barras.update_layout(height=300, barcornerradius=4,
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
    heat.update_layout(height=300,
                       yaxis=dict(autorange="reversed",
                                  **{**EJE_Y, "gridcolor": "rgba(0,0,0,0)"}),
                       xaxis=EJE_X,
                       title=dict(text="Firma solar (hora × mes)", font=dict(size=15)),
                       **PLOT)
    c_heat.plotly_chart(heat, width="stretch")

    tabla("Ver los datos en tabla", [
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

    anios = list(range(len(fc.acumulado_eur)))
    flujo_fig = go.Figure()
    flujo_fig.add_scatter(x=anios, y=fc_sin.acumulado_eur, name="Sin ninguna ayuda",
                          mode="lines", line=dict(color=GRIS_SERIE, width=2),
                          hovertemplate="año %{x} · %{y:,.0f} €<extra>sin ayuda</extra>")
    flujo_fig.add_scatter(x=anios, y=fc.acumulado_eur, name=f"Con ayuda del {ayuda_pct} %",
                          mode="lines", line=dict(color=AZUL, width=2),
                          hovertemplate="año %{x} · %{y:,.0f} €<extra>con ayuda</extra>")
    flujo_fig.add_hline(y=0, line=dict(color=BASE, width=1))
    if fc.payback_descontado_anios:
        x_pb = ec.payback_con_ayuda_anios
        flujo_fig.add_scatter(x=[x_pb], y=[0], mode="markers", showlegend=False,
                              marker=dict(size=10, color=AZUL,
                                          line=dict(color="white", width=2)),
                              hoverinfo="skip")
        flujo_fig.add_annotation(x=x_pb, y=0, text=f"recuperada en {es(x_pb, 1)} años",
                                 showarrow=False, yshift=18,
                                 font=dict(size=13, color=TINTA))
    flujo_fig.update_layout(height=340, xaxis=dict(title="Año", dtick=5, **EJE_X),
                            yaxis=dict(title="€ acumulados", **EJE_Y),
                            legend=dict(orientation="h", y=1.12, x=0),
                            title=dict(text="La inversión, año a año",
                                       font=dict(size=15)), **PLOT)
    st.plotly_chart(flujo_fig, width="stretch")
    st.caption("Con degradación de placas, subida de la luz y el tope de compensación "
               "del RD 244/2019 (el excedente nunca se paga por encima de lo que compras).")

    col_torn, col_dim = st.columns(2)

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
    torn.add_annotation(x=0, y=len(vs) - 0.3, text="VAN 0", showarrow=False, xshift=6,
                        xanchor="left", font=dict(size=12, color=TINTA_2))
    torn.update_layout(height=340, barmode="overlay", barcornerradius=4,
                       xaxis=dict(title="VAN a 25 años (€)",
                                  **{**EJE_X, "showgrid": True, "gridcolor": GRID}),
                       yaxis=dict(tickfont=dict(color=TINTA, size=13)),
                       legend=dict(orientation="h", y=-0.30, x=0),
                       title=dict(text="Qué mueve el resultado", font=dict(size=15)),
                       **PLOT)
    col_torn.plotly_chart(torn, width="stretch")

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
                     showlegend=False,
                     marker=dict(size=11, color=AZUL, line=dict(color="white", width=2)),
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
    dfig.update_layout(height=340, xaxis=dict(title="Potencia (kWp)", **EJE_X),
                       yaxis=dict(title="VAN a 25 años (€)", **EJE_Y),
                       title=dict(text="Cuánta potencia conviene", font=dict(size=15)),
                       **PLOT)
    col_dim.plotly_chart(dfig, width="stretch")
    if abs(kwp - dim.kwp_recomendado) >= 1:
        col_dim.button(
            f"Usar el óptimo: {es(dim.kwp_recomendado)} kWp",
            on_click=lambda v=int(dim.kwp_recomendado): st.session_state.update(kwp=v))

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
        land.update_layout(barmode="stack", bargap=0.3, height=190, barcornerradius=4,
                           xaxis=dict(range=[0, 100], ticksuffix=" %", **EJE_X),
                           yaxis=dict(showticklabels=False),
                           legend=dict(orientation="h", y=-0.4, x=0),
                           title=dict(text="Reparto de luz bajo la pérgola",
                                      font=dict(size=15)), **PLOT)
        st.plotly_chart(land, width="stretch")
        st.caption(f"Se ocupa un parche de {es(ag.area_terreno_m2)} m²; el resto de la "
                   "finca no cambia.")
    with s2:
        kpi(s2, VERDE, "Doble uso del suelo (LER)", f"{es(ag.ler, 2)}×",
            "produce más que separar energía y pasto")
        st.markdown("")
        kpi(s2, AZUL, "Prado ocupado", f"{es(ag.area_terreno_m2)} m²",
            f"para {es(kwp)} kWp elevados")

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
        gauge.update_layout(height=250, title=dict(
            text="Estrés térmico (THI)", x=.5, font=dict(size=15, color=TINTA)), **PLOT)
        st.plotly_chart(gauge, width="stretch")
    with t2:
        st.markdown(
            f'<p class="nota" style="font-size:1.0rem;padding-top:2.6rem">THI de verano '
            f'≈ <b>{es(valor_thi)}</b> (estrés {clasifica_thi(valor_thi)}): en el clima '
            'oceánico el beneficio de la placa elevada es el <b>refugio de lluvia y '
            'viento</b>, no la sombra anti-calor del sur. Ese es el ángulo de frontera '
            'del proyecto.</p>', unsafe_allow_html=True)

    tabla("Ver la escala THI en tabla", [
        {"THI": "menos de 68", "Nivel": "sin estrés"},
        {"THI": "68 – 71", "Nivel": "leve"},
        {"THI": "72 – 79", "Nivel": "moderado"},
        {"THI": "80 o más", "Nivel": "severo"},
        {"THI": f"Asturias verano ≈ {es(valor_thi)}", "Nivel": clasifica_thi(valor_thi)}])

# --------------------------------------------------- IMPACTO
imp_obj = None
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
        st.caption(f"Escenario transparente ({es(imp_obj.granjas_adoptan)} de {n_granjas} "
                   "granjas, dato oficial), no una promesa. El efecto de fondo: margen "
                   "que hace posible el relevo generacional.")
    else:
        st.caption(f"Para {concejo} no hay censo de granjas verificado; el escenario "
                   "agregado se muestra con Tineo (dato oficial).")

# --------------------------------------------------- INFORME
with tab_informe:
    st.caption("Una hoja imprimible con todo el escenario (energía, economía a 25 años, "
               "suelo, ganado, impacto y marco legal con fuentes) para llevar al banco, "
               "a la cooperativa o a la mesa de la cocina.")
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
        nombre_granja=nombre_granja.strip(),
    )
    st.download_button("Descargar informe (HTML)", data=informe_html(_datos),
                       file_name=f"informe_agrivoltaica_{int(vacas)}vacas_{int(kwp)}kWp.html",
                       mime="text/html")
