"""Teitu — calculadora agrivoltaica ganadera (dashboard profesional, It-9).

Marca: *teitu* es el techo vegetal de las cabañas de Somiedo y Teverga que lleva siglos
dando refugio al ganado en las brañas; la placa elevada es un teitu moderno: refugio para
las vacas, energía para la granja.

Estructura de producto: parámetros en la barra lateral (agrupados, con ayuda en llano),
KPIs arriba siempre visibles y el contenido en pestañas (energía y ahorro / suelo y ganado /
concejo / marco legal / informe). Paleta verde/azul/naranja sobre blanco, IBM Plex Sans.
Núcleo de cálculo intacto en app/core/.
"""
from __future__ import annotations

import math

import plotly.graph_objects as go
import streamlit as st

from app.core.solar import MESES, produccion_fv, ubicacion, concejos
from app.core.agrivoltaic import evaluar_por_potencia
from app.core.economics import (evaluar_economia, consumo_granja, flujo_caja_acumulado,
                                VIDA_UTIL_ANIOS, PRECIO_COMPRA)
from app.core.perfil import (simular_autoconsumo, matriz_generacion_horaria,
                             generacion_horaria_dia, perfil_carga_diaria, balance_mensual,
                             DIAS_MES, HORAS_LUZ_MES, PESOS_CARGA_LACTEA)
from app.core.confort import thi, clasifica_thi, ASTURIAS_VERANO_T, ASTURIAS_VERANO_RH
from app.core.informe import DatosInforme, informe_html
from app.core.impacto import impacto_agregado, GRANJAS_LECHE_CONCEJO
from app.core.importador import parse_consumo
from app.core.legal import MARCO_LEGAL, ESTADOS

st.set_page_config(
    page_title="Teitu · Agrivoltaica ganadera asturiana",
    page_icon="🌤️",
    layout="wide",
    menu_items={
        "About": (
            "**Teitu** — sol y pasto en la misma finca.\n\n"
            "Calculadora de agrivoltaica ganadera para la Asturias rural. "
            "Fuentes: PVGIS v5.2 (JRC) · AEMET 1991-2020 · BOE · MITECO 2025."
        ),
    },
)

# ---- paleta (verde/azul/naranja sobre blanco) ----
VERDE = "#107c41"     # ahorro / energía / positivo
AZUL = "#0a6ed1"      # cobertura / estructura
NARANJA = "#ea7600"   # solar / generación / atención
GRIS = "#5b6b7b"
GRIS_CLARO = "#e3e8ee"
TINTA = "#1b2733"
PLOT = dict(paper_bgcolor="white", plot_bgcolor="white",
            font=dict(family="IBM Plex Sans, sans-serif", size=14, color=TINTA),
            margin=dict(l=10, r=10, t=40, b=10))

st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&display=swap');
      html, body, [class*="css"], [class*="st-"] { font-family: 'IBM Plex Sans', sans-serif; }
      .stApp { background: #ffffff; }
      .block-container { max-width: 1180px; padding-top: 2.6rem; }
      /* cabecera / marca */
      .brand { display:flex; align-items:baseline; gap:.7rem; flex-wrap:wrap; }
      .brand-name { font-size: 2.2rem; font-weight: 700; color:#107c41; letter-spacing:-.02em; }
      .brand-tag { font-size: 1.05rem; color:#1b2733; font-weight: 500; }
      .dash-sub { color: #5b6b7b; font-size: 1rem; margin-top: .2rem; }
      .chips { margin-top:.55rem; }
      .chip { display:inline-block; background:#f4f6f8; border:1px solid #e3e8ee; color:#5b6b7b;
              font-size:.78rem; font-weight:600; border-radius:99px; padding:.15rem .65rem;
              margin-right:.35rem; }
      /* secciones y KPIs */
      .sech { font-size: 1.15rem; font-weight: 600; color: #1b2733; margin: 1.2rem 0 .2rem 0;
              padding-left: .55rem; border-left: 4px solid #0a6ed1; }
      .kpi { background:#fff; border:1px solid #e3e8ee; border-top:4px solid #5b6b7b;
             border-radius:.6rem; padding:.9rem 1rem; box-shadow:0 1px 2px rgba(27,39,51,.05); }
      .kpi.green { border-top-color:#107c41; } .kpi.blue { border-top-color:#0a6ed1; }
      .kpi.orange{ border-top-color:#ea7600; } .kpi.gray { border-top-color:#5b6b7b; }
      .kpi-l { font-size:.78rem; font-weight:600; color:#5b6b7b; text-transform:uppercase;
               letter-spacing:.04em; }
      .kpi-v { font-size:1.85rem; font-weight:700; color:#1b2733; line-height:1.1; margin-top:.1rem; }
      .kpi-u { font-size:.85rem; color:#5b6b7b; }
      [data-testid="stMetricValue"] { font-size:1.7rem; }
      /* pestañas grandes y legibles */
      button[data-baseweb="tab"] p { font-size:1.02rem; font-weight:600; }
      /* tarjetas del marco legal */
      .legal-card { background:#fff; border:1px solid #e3e8ee; border-radius:.6rem;
                    padding:1rem 1.2rem; margin-bottom:.8rem;
                    box-shadow:0 1px 2px rgba(27,39,51,.05); }
      .legal-tema { font-weight:700; font-size:1.05rem; color:#1b2733; }
      .legal-badge { display:inline-block; font-size:.75rem; font-weight:700; color:#fff;
                     border-radius:99px; padding:.1rem .6rem; margin-left:.5rem;
                     vertical-align:middle; }
      .legal-res { margin:.4rem 0 .3rem 0; color:#1b2733; }
      .legal-src { font-size:.85rem; color:#5b6b7b; }
      /* barra lateral */
      section[data-testid="stSidebar"] { background:#f7f9fa; border-right:1px solid #e3e8ee; }
      section[data-testid="stSidebar"] .brand-name { font-size:1.5rem; }
      /* oculta el texto en inglés del file_uploader (drag-drop, "200MB per file")
         y el icono material, que sin la fuente cargada se pinta como la palabra "upload" */
      [data-testid="stFileUploaderDropzoneInstructions"] { display:none; }
      [data-testid="stFileUploaderDropzone"] [data-testid="stIconMaterial"] { display:none; }
      [data-testid="stFileUploaderDropzone"] { padding:.5rem 1rem; }
    </style>
    """,
    unsafe_allow_html=True,
)


def es(n: float, dec: int = 0) -> str:
    s = f"{n:,.{dec}f}"
    return s.replace(",", "·").replace(".", ",").replace("·", ".")


def kpi(col, clase, label, value, unit=""):
    col.markdown(f'<div class="kpi {clase}"><div class="kpi-l">{label}</div>'
                 f'<div class="kpi-v">{value}</div><div class="kpi-u">{unit}</div></div>',
                 unsafe_allow_html=True)


def sech(t):
    st.markdown(f'<div class="sech">{t}</div>', unsafe_allow_html=True)


def anios_o_nada(v: float) -> tuple[str, str]:
    """(valor, unidad) para un payback que puede no llegar en la vida útil del sistema."""
    if not math.isfinite(v) or v > VIDA_UTIL_ANIOS:
        return "—", f"no se paga en {VIDA_UTIL_ANIOS} años"
    return es(v, 1), "años"


def donut(pct, color, titulo):
    pct = max(0.0, min(100.0, pct))
    fig = go.Figure(go.Pie(values=[pct, 100 - pct], hole=.72, sort=False,
                           marker=dict(colors=[color, GRIS_CLARO]),
                           textinfo="none", hoverinfo="skip"))
    fig.update_layout(showlegend=False, height=200, title=dict(text=titulo, x=.5, y=.97,
                      font=dict(size=14, color=TINTA)),
                      annotations=[dict(text=f"<b>{es(pct)}%</b>", x=.5, y=.5,
                                        font=dict(size=30, color=TINTA), showarrow=False)],
                      **PLOT)
    return fig


def gauge_thi(valor):
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=valor,
        number=dict(font=dict(size=34, color=TINTA), valueformat=".0f"),
        gauge=dict(
            axis=dict(range=[50, 100], tickwidth=1, tickcolor=GRIS),
            bar=dict(color=TINTA, thickness=.18),
            steps=[dict(range=[50, 72], color="#c6e7d4"),
                   dict(range=[72, 80], color="#ffe08a"),
                   dict(range=[80, 90], color="#f6b26b"),
                   dict(range=[90, 100], color="#e06666")],
            threshold=dict(line=dict(color=TINTA, width=4), value=valor))))
    fig.update_layout(height=240, title=dict(
        text="Estrés térmico del ganado (THI)", x=.5, font=dict(size=14, color=TINTA)), **PLOT)
    return fig


def csv_ejemplo(vacas: int) -> str:
    """CSV de ejemplo (24 h) con la curva láctea típica, escalado al nº de vacas."""
    diario = consumo_granja(vacas) / 365.0
    total = sum(PESOS_CARGA_LACTEA)
    filas = ["hora;kwh"]
    for h, p in enumerate(PESOS_CARGA_LACTEA):
        filas.append(f"{h};{diario * p / total:.2f}".replace(".", ","))
    return "\n".join(filas) + "\n"


# ===================== barra lateral: parámetros =====================
with st.sidebar:
    st.markdown('<div class="brand"><span class="brand-name">Teitu</span></div>'
                '<div class="dash-sub">Parámetros de tu granja</div>', unsafe_allow_html=True)
    st.divider()

    st.markdown("**Tu granja**")
    concejo = st.selectbox("Concejo", concejos(), index=0,
                           help="Cada concejo usa su recurso solar real de PVGIS v5.2 "
                                "(irradiación mes a mes en el plano de las placas).")
    ubic = ubicacion(concejo)
    yield_kwp = produccion_fv(1.0, ubic).yield_kwh_kwp
    vacas = st.slider("Vacas", 5, 200, 40, step=5,
                      help="Con el número de vacas estimamos el consumo eléctrico anual "
                           "(516 kWh por vaca y año, estudio de Castilla y León).")

    st.markdown("**El sistema**")
    sugerido = min(100, max(3, round(consumo_granja(vacas) / yield_kwp)))
    kwp = st.slider("Potencia FV (kWp)", 3, 100, int(sugerido), step=1,
                    help=f"Sugerencia para {vacas} vacas en {concejo}: ~{sugerido} kWp "
                         "(la potencia que genera al año lo que consume la granja).")
    gcr = st.select_slider("Luz que llega al pasto",
                           options=[0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50],
                           value=0.35, format_func=lambda g: f"{int((1 - g) * 100)} %",
                           help="Separación entre placas: más luz al pasto = menos placas "
                                "por metro de prado (y al revés). Es el reparto del sol "
                                "entre la hierba y la energía.")

    st.markdown("**Economía**")
    ayuda_pct = st.slider("Ayuda a la inversión (%)", 0, 65, 40, step=5,
                          help="Ayuda a fondo perdido de modernización de explotaciones "
                               "(Asturias, hasta el 65 %). La tratamos como extra: la "
                               "pestaña de resultados muestra también el caso sin ayuda.")
    premium_pct = st.slider("Sobrecoste pérgola (%)", 30, 100, 60, step=5,
                            help="Cuánto encarece elevar la estructura a altura de vacuno "
                                 "frente a una instalación normal sobre suelo. No hay dato "
                                 "publicado: es una asunción que puedes mover (50-100 % "
                                 "según la literatura).")

    st.markdown("**Tu consumo real** *(opcional)*")
    up = st.file_uploader("Factura / CSV de consumo",
                          type=["csv", "txt"],
                          help="Sube tu consumo en kWh (24 valores horarios, 12 mensuales "
                               "o un año completo hora a hora) y el cálculo usa tus datos "
                               "en vez de la estimación por vacas.")
    st.download_button("Descargar CSV de ejemplo (24 h)", data=csv_ejemplo(vacas),
                       file_name="ejemplo_consumo_24h.csv", mime="text/csv",
                       help="Plantilla con la curva típica de una granja de leche: "
                            "rellénala con tus lecturas y súbela.")

# ---- consumo: importado si hay CSV, si no estimado por nº de vacas ----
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
        else:
            st.sidebar.warning("El archivo no tiene datos de consumo legibles — "
                               "usando la estimación por vacas.")
    except Exception:
        st.sidebar.warning("No se pudo leer el archivo (¿es un CSV de números en kWh?) — "
                           "usando la estimación por vacas.")

# ===================== cálculo (núcleo intacto) =====================
ag = evaluar_por_potencia(kwp, gcr, ubic)
sc = simular_autoconsumo(kwp, consumo_anual, ubic, pesos_carga=pesos_carga)
ec = evaluar_economia(kwp, ag.energia_anual_kwh, vacas, ayuda_frac=ayuda_pct / 100,
                      premium=1 + premium_pct / 100,
                      fraccion_autoconsumo_override=sc.fraccion_autoconsumo,
                      consumo_anual_override=consumo_anual)
valor_thi = thi(ASTURIAS_VERANO_T, ASTURIAS_VERANO_RH)

# ===================== cabecera =====================
st.markdown(
    '<div class="brand"><span class="brand-name">Teitu</span>'
    '<span class="brand-tag">— sol y pasto en la misma finca</span></div>'
    '<div class="dash-sub">Agrivoltaica ganadera para la Asturias rural: placas elevadas '
    'sobre el prado que dan refugio al ganado y energía a la granja, como los teitos de '
    'las brañas. Cálculo con el recurso solar real de tu concejo.</div>'
    '<div class="chips"><span class="chip">PVGIS v5.2 · JRC</span>'
    '<span class="chip">AEMET 1991-2020</span><span class="chip">BOE</span>'
    '<span class="chip">MITECO 2025</span></div>',
    unsafe_allow_html=True,
)
st.caption(fuente_consumo)

# ===================== KPIs =====================
k1, k2, k3, k4, k5 = st.columns(5)
kpi(k1, "green", "Ahorro anual", f"{es(ec.ahorro_anual_eur)} €", "factura eléctrica")
kpi(k2, "blue", "Cobertura", f"{es(ec.cobertura_demanda * 100)} %", "de tu consumo")
pv, pu = anios_o_nada(ec.payback_con_ayuda_anios)
psv, _ = anios_o_nada(ec.payback_anios)
kpi(k3, "orange", "Se paga en", pv,
    pu if pv == "—" else f"{pu} · sin ayuda: {psv if psv != '—' else 'no llega'}")
kpi(k4, "gray", "Inversión", f"{es(ec.capex_eur)} €",
    f"ayuda: {es(ec.ayuda_eur)} €" if ec.ayuda_eur > 0 else "sin ayuda aplicada")
kpi(k5, "green", "Tu kWh propio", f"{es(ec.lcoe_eur_kwh, 3)} €",
    f"red ≈ {es(PRECIO_COMPRA, 2)} €")

st.write("")

# ===================== pestañas =====================
tab_energia, tab_suelo, tab_concejo, tab_legal, tab_informe = st.tabs(
    ["☀️ Energía y ahorro", "🐄 Suelo y ganado", "🏔️ Tu concejo",
     "⚖️ Marco legal y ayudas", "📄 Informe"])

# ---------- pestaña 1: energía y ahorro ----------
with tab_energia:
    sech("Cuándo se produce y cuándo se consume")
    prod = produccion_fv(kwp, ubic)
    gen_dia = [sum(generacion_horaria_dia(prod.energia_mensual_kwh[m], DIAS_MES[m],
                  HORAS_LUZ_MES[m])[h] for m in range(12)) / 12 for h in range(24)]
    carga = perfil_carga_diaria(consumo_anual, pesos_carga)
    horas = list(range(24))
    curva = go.Figure()
    curva.add_scatter(x=horas, y=gen_dia, name="Generación solar", mode="lines",
                      line=dict(color=NARANJA, width=3), fill="tozeroy",
                      fillcolor="rgba(234,118,0,.12)")
    curva.add_scatter(x=horas, y=carga, name="Consumo de la granja", mode="lines",
                      line=dict(color=AZUL, width=3))
    curva.update_layout(height=300, xaxis=dict(title="Hora del día", dtick=3, ticksuffix="h"),
                        yaxis=dict(title="kWh/h"), legend=dict(orientation="h", y=-.25),
                        title=dict(text="Día medio: el sol pega al mediodía, el ordeño "
                                        "al alba y al ocaso", font=dict(size=14)), **PLOT)
    st.plotly_chart(curva, width="stretch")
    st.caption(f"Autoconsumo directo: {es(sc.fraccion_autoconsumo * 100)} % de lo generado. "
               "El desfase entre el mediodía solar y los ordeños es lo que vierte parte de "
               "la energía a la red; una batería o mover tareas al mediodía lo reduce.")

    m1, m2 = st.columns(2)
    autoc_mes, exced_mes, red_mes = balance_mensual(kwp, consumo_anual, ubic, pesos_carga)
    bal = go.Figure()
    bal.add_bar(x=MESES, y=[round(v) for v in autoc_mes], name="Sol aprovechado en casa",
                marker_color=VERDE, hovertemplate="%{x}: %{y} kWh<extra>Autoconsumo</extra>")
    bal.add_bar(x=MESES, y=[round(v) for v in red_mes], name="Comprado a la red",
                marker_color=GRIS, hovertemplate="%{x}: %{y} kWh<extra>Red</extra>")
    bal.add_bar(x=MESES, y=[round(v) for v in exced_mes], name="Vertido a la red",
                marker_color=NARANJA, hovertemplate="%{x}: %{y} kWh<extra>Excedente</extra>")
    bal.update_layout(barmode="stack", height=320,
                      xaxis=dict(categoryorder="array", categoryarray=MESES),
                      yaxis=dict(title="kWh"), legend=dict(orientation="h", y=-.25),
                      title=dict(text="Balance mensual: de dónde sale tu electricidad",
                                 font=dict(size=14)), **PLOT)
    m1.plotly_chart(bal, width="stretch")

    M = matriz_generacion_horaria(kwp, ubic)
    heat = go.Figure(go.Heatmap(z=M, x=[f"{h}h" for h in range(24)], y=MESES,
                                colorscale=[[0, "#ffffff"], [.5, NARANJA], [1, "#7a2e00"]],
                                colorbar=dict(title="kWh"),
                                hovertemplate="%{y} · %{x}<br>%{z:.1f} kWh<extra></extra>"))
    heat.update_layout(height=320, yaxis=dict(autorange="reversed"),
                       title=dict(text="Firma solar (hora × mes)", font=dict(size=14)),
                       **PLOT)
    m2.plotly_chart(heat, width="stretch")

    sech("Cuándo se paga la inversión")
    anios_fc = list(range(VIDA_UTIL_ANIOS + 1))
    fc_sin = flujo_caja_acumulado(ec.capex_eur, ec.ahorro_anual_eur)
    caja = go.Figure()
    caja.add_hline(y=0, line=dict(color=GRIS, width=1, dash="dot"))
    caja.add_scatter(x=anios_fc, y=fc_sin, name="Sin ayuda", mode="lines",
                     line=dict(color=GRIS, width=3, dash="dash"),
                     hovertemplate="Año %{x}: %{y:,.0f} €<extra>Sin ayuda</extra>")
    if ec.ayuda_eur > 0:
        fc_con = flujo_caja_acumulado(ec.capex_eur - ec.ayuda_eur, ec.ahorro_anual_eur)
        caja.add_scatter(x=anios_fc, y=fc_con, name=f"Con ayuda del {ayuda_pct} %",
                         mode="lines", line=dict(color=VERDE, width=3),
                         hovertemplate="Año %{x}: %{y:,.0f} €<extra>Con ayuda</extra>")
    marcas = [(ec.payback_anios, "sin ayuda", GRIS)]
    if ec.ayuda_eur > 0:
        marcas.append((ec.payback_con_ayuda_anios, "se paga aquí", VERDE))
    for pb, etiqueta, color in marcas:
        if math.isfinite(pb) and pb <= VIDA_UTIL_ANIOS:
            caja.add_vline(x=pb, line=dict(color=color, width=1, dash="dot"))
            caja.add_annotation(x=pb, y=0, text=f"{etiqueta}: {es(pb, 1)} años",
                                showarrow=True, arrowhead=2, ay=-40,
                                font=dict(size=12, color=color))
    caja.update_layout(height=320, xaxis=dict(title="Año", dtick=5),
                       yaxis=dict(title="€ acumulados", tickformat=",.0f"),
                       legend=dict(orientation="h", y=-.25),
                       title=dict(text=f"Flujo de caja acumulado a {VIDA_UTIL_ANIOS} años "
                                       "(donde la curva cruza el cero, está pagado)",
                                  font=dict(size=14)), **PLOT)
    st.plotly_chart(caja, width="stretch")
    if not math.isfinite(ec.payback_anios):
        st.warning("Con estos parámetros el ahorro anual no cubre el mantenimiento: "
                   "el sistema no se amortiza. Prueba con menos potencia o más ayuda.")

# ---------- pestaña 2: suelo y ganado ----------
with tab_suelo:
    g1, g2, g3 = st.columns(3)
    g1.plotly_chart(donut(ec.cobertura_demanda * 100, AZUL, "Cobertura de la demanda"),
                    width="stretch")
    g2.plotly_chart(donut(sc.fraccion_autoconsumo * 100, NARANJA, "Autoconsumo directo"),
                    width="stretch")
    g3.plotly_chart(gauge_thi(valor_thi), width="stretch")

    sech("Uso del suelo")
    u1, u2 = st.columns([3, 1])
    luz = ag.transmitancia_pasto * 100
    land = go.Figure()
    land.add_bar(y=["Finca"], x=[luz], orientation="h", name="Pasto con luz",
                 marker_color=VERDE, hovertemplate="Luz al pasto %{x:.0f}%<extra></extra>")
    land.add_bar(y=["Finca"], x=[100 - luz], orientation="h", name="Sombra de placa",
                 marker_color=NARANJA, hovertemplate="Sombra %{x:.0f}%<extra></extra>")
    land.update_layout(barmode="stack", height=160,
                       xaxis=dict(range=[0, 100], ticksuffix=" %"),
                       yaxis=dict(showticklabels=False), legend=dict(orientation="h", y=-.3),
                       title=dict(text="Reparto de luz en la franja con placas",
                                  font=dict(size=14)), **PLOT)
    u1.plotly_chart(land, width="stretch")
    kpi(u2, "green", "Doble uso (LER)", f"{es(ag.ler, 2)}×", "índice técnico")
    u2.metric("Prado ocupado", f"{es(ag.area_terreno_m2)} m²")
    st.caption(f"Solo se ocupa una esquina del prado ({es(ag.area_terreno_m2)} m²): el resto "
               "sigue dando pasto y, bajo las placas elevadas, el ganado se resguarda de la "
               "lluvia y el viento.")

    sech("El ganado, a gusto")
    st.markdown(
        f"En el verano asturiano el índice de estrés térmico (THI) ronda **{es(valor_thi)}** "
        f"(estrés *{clasifica_thi(valor_thi)}*, no severo). Por eso aquí lo que más aporta "
        "la placa elevada es el **refugio** de lluvia y viento — el teitu de las brañas, en "
        "versión solar —, no la sombra contra el calor como en el sur seco.")

# ---------- pestaña 3: tu concejo ----------
with tab_concejo:
    sech("Recurso solar de los concejos ganaderos")
    yields = {c: produccion_fv(1.0, ubicacion(c)).yield_kwh_kwp for c in concejos()}
    orden = sorted(yields, key=yields.get)
    comp = go.Figure(go.Bar(
        y=orden, x=[yields[c] for c in orden], orientation="h",
        marker_color=[VERDE if c == concejo else GRIS_CLARO for c in orden],
        text=[f"{es(yields[c])} kWh/kWp" for c in orden], textposition="auto",
        hovertemplate="%{y}: %{x:.0f} kWh por kWp y año<extra></extra>"))
    comp.update_layout(height=280, xaxis=dict(title="kWh por kWp instalado y año"),
                       title=dict(text="Productividad solar por concejo (PVGIS v5.2, "
                                       "mismo modelo de pérdidas)", font=dict(size=14)),
                       **PLOT)
    st.plotly_chart(comp, width="stretch")
    st.caption("Somiedo produce menos en invierno porque su horizonte de montaña recorta el "
               "sol (PVGIS lo modela): es una variación real del territorio, no un error.")

    if concejo in GRANJAS_LECHE_CONCEJO:
        n_granjas = GRANJAS_LECHE_CONCEJO[concejo]
        sech(f"Y si {concejo} se suma")
        adopcion = st.slider(
            f"Adopción en {concejo} (% de ~{n_granjas} granjas de leche)", 5, 100, 10,
            step=5, help="Escenario transparente, no promesa: cuántas de las granjas de "
                         "leche del concejo (dato oficial) instalarían un sistema como el tuyo.")
        imp_obj = impacto_agregado(ag.energia_anual_kwh, ec.ahorro_anual_eur, n_granjas,
                                   adopcion / 100)
        i1, i2, i3 = st.columns(3)
        kpi(i1, "green", "Energía limpia",
            f"{es(imp_obj.energia_limpia_anual_kwh / 1000)}", "MWh/año")
        kpi(i2, "blue", "CO₂ evitado", f"{es(imp_obj.co2_evitado_t_anio)}", "t/año")
        kpi(i3, "orange", "Queda en el concejo",
            f"{es(imp_obj.ahorro_agregado_eur_anio)} €", "al año")
        st.caption("Factor de emisión de la red española: 0,258 kg CO₂/kWh (MITECO 2025). "
                   "El ahorro agregado es renta que no sale del territorio.")
    else:
        imp_obj = None
        st.info(f"Para {concejo} no hay censo oficial verificado de granjas de leche, así "
                "que no inventamos el escenario de adopción. El dato existe para Tineo "
                "(374 explotaciones, estadística ganadera de Asturias).")

# ---------- pestaña 4: marco legal y ayudas ----------
with tab_legal:
    sech("Marco legal y ayudas, con la fuente en la mano")
    st.markdown("La rentabilidad del sistema **se sostiene sin ayudas**; las ayudas son un "
                "extra que adelanta la amortización. Cada afirmación de esta pestaña está "
                "citada en su fuente oficial (BOE / Principado de Asturias), no de memoria.")
    for it in MARCO_LEGAL:
        etiqueta, color = ESTADOS[it.estado]
        st.markdown(
            f'<div class="legal-card">'
            f'<span class="legal-tema">{it.tema}</span>'
            f'<span class="legal-badge" style="background:{color}">{etiqueta}</span>'
            f'<div class="legal-res">{it.resumen}</div>'
            f'<div class="legal-src">{it.norma} · '
            f'<a href="{it.fuente_url}" target="_blank">{it.fuente_label}</a></div>'
            f'</div>',
            unsafe_allow_html=True)
    st.caption("Los criterios técnicos de la agrivoltaica para la PAC están por concretar "
               "en desarrollo normativo: por eso este proyecto los trata como incertidumbre "
               "y no apoya ningún número en ellos.")

# ---------- pestaña 5: informe ----------
with tab_informe:
    sech("Informe imprimible")
    st.markdown("Descarga el estudio completo de tu escenario en una hoja imprimible: "
                "parámetros, energía, economía (con y sin ayuda), uso del suelo, confort "
                "del ganado, impacto del concejo y marco legal con fuentes. Pensado para "
                "llevar al banco, a la cooperativa o a la oficina comarcal.")
    _datos = DatosInforme(
        vacas=int(vacas), kwp=float(kwp), gcr=float(gcr), ubicacion=ubic.nombre,
        energia_anual_kwh=ag.energia_anual_kwh, yield_kwh_kwp=yield_kwp,
        area_m2=ag.area_terreno_m2, luz_pasto_pct=ag.transmitancia_pasto * 100, ler=ag.ler,
        consumo_anual_kwh=ec.consumo_anual_kwh,
        autoconsumo_pct=sc.fraccion_autoconsumo * 100,
        cobertura_pct=ec.cobertura_demanda * 100, ahorro_anual_eur=ec.ahorro_anual_eur,
        capex_eur=ec.capex_eur, payback_anios=ec.payback_anios,
        payback_ayuda_anios=ec.payback_con_ayuda_anios, lcoe_eur_kwh=ec.lcoe_eur_kwh,
        thi=valor_thi, thi_nivel=clasifica_thi(valor_thi),
        ayuda_eur=ec.ayuda_eur, ayuda_pct=float(ayuda_pct), premium_pct=float(premium_pct),
        impacto_granjas=int(imp_obj.granjas_adoptan) if imp_obj else 0,
        impacto_mwh=(imp_obj.energia_limpia_anual_kwh / 1000) if imp_obj else 0,
        impacto_co2_t=imp_obj.co2_evitado_t_anio if imp_obj else 0,
        impacto_ahorro_eur=imp_obj.ahorro_agregado_eur_anio if imp_obj else 0,
        impacto_concejo=concejo,
    )
    st.download_button("⬇️ Descargar informe (HTML)", data=informe_html(_datos),
                       file_name=f"teitu_{concejo.lower().replace(' ', '_')}"
                                 f"_{int(vacas)}vacas_{int(kwp)}kwp.html",
                       mime="text/html", type="primary")

# ===================== pie =====================
st.divider()
st.caption("**Teitu** · agrivoltaica ganadera asturiana — proyecto para el reto de "
           "despoblación rural (modernización del sector primario), Becas Excelencia de la "
           "Fundación Caja Rural de Asturias. Fuentes: PVGIS v5.2 (JRC) · consumo 516 "
           "kWh/vaca·año (estudio Castilla y León) · CAPEX FV 800-1.400 €/kWp (mercado ES "
           "2026) · THI NRC 1971 · factor CO₂ red 0,258 kg/kWh (MITECO 2025). El sobrecoste "
           "de la estructura elevada es una asunción ajustable, no un dato.")
