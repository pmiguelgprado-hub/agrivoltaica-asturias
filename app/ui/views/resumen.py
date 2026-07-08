"""Ventana Resumen — accesible (texto grande, español llano, las cifras que importan)."""
import streamlit as st

from app.ui import charts
from app.ui.theme import header, kpi, sech, subc, es, SOL, TEAL
from app.core.impacto import impacto_agregado, GRANJAS_LECHE_CONCEJO

res = st.session_state["res"]
ec, inp, ag = res.ec, res.inp, res.ag

header("Resumen", "Qué consigue tu granja con placas sobre el pasto.")
if inp.aviso_recurso:
    st.warning(inp.aviso_recurso)

c = st.columns([2, 1, 1, 1, 1])
kpi(c[0], "green", "Ahorro al año", f"{es(ec.ahorro_anual_eur)} €", "en la factura de la luz", mega=True)
kpi(c[1], "teal", "Cubre tu consumo", f"{es(ec.cobertura_demanda * 100)} %", "de la electricidad")
kpi(c[2], "sol", "Se paga en", f"{es(ec.payback_con_ayuda_anios, 1)}", f"años · ayuda {inp.ayuda_pct} %")
kpi(c[3], "g2", "Tu kWh cuesta", f"{es(ec.lcoe_eur_kwh, 3)} €", f"la red ≈ {es(inp.precio_compra, 2)} €")
kpi(c[4], "green", "Doble uso", f"{es(ag.ler, 2)}×", "pasto + energía")

sech("El día de tu granja")
cg = st.columns([5, 2])
with cg[0]:
    st.plotly_chart(charts.dia_curva(res.gen_dia, res.carga), width="stretch")
with cg[1]:
    st.markdown('<div class="donut-label">Aprovechas del sol</div>', unsafe_allow_html=True)
    st.plotly_chart(charts.donut(res.sc.fraccion_autoconsumo * 100, SOL, height=150),
                    width="stretch")
    st.markdown('<div class="donut-label">Te cubre el sol</div>', unsafe_allow_html=True)
    st.plotly_chart(charts.donut(ec.cobertura_demanda * 100, TEAL, height=150),
                    width="stretch")
st.caption(f"De cada 100 kWh que producen las placas, la granja usa "
           f"{es(res.sc.fraccion_autoconsumo * 100)} al momento y el resto se vierte a la "
           f"red y se compensa. De cada 100 kWh que consume la granja, "
           f"{es(ec.cobertura_demanda * 100)} salen del sol.")

sech("En una frase")
st.markdown(
    f'<div class="verdict">Con <b>{inp.kwp} kWp</b> de placas elevadas sobre el pasto, tu granja '
    f'de <b>{inp.vacas} vacas</b> en <b>{inp.loc_label}</b> ahorra <b>{es(ec.ahorro_anual_eur)} € '
    f'al año</b>, cubre el <b>{es(ec.cobertura_demanda * 100)} %</b> de su electricidad y se '
    f'recupera en <b>{es(ec.payback_con_ayuda_anios, 1)} años</b> con la ayuda. '
    f'Y <b>sin perder pasto</b>: las vacas siguen pastando bajo las placas.</div>',
    unsafe_allow_html=True)

sech("Si el entorno se suma")
subc("Efecto agregado si varias granjas de tu zona instalan lo mismo. Tú pones los números.")
preset = next((c for c in GRANJAS_LECHE_CONCEJO if c in inp.loc_label), None)
n_def = GRANJAS_LECHE_CONCEJO.get(preset, 30)
cc = st.columns(2)
n_granjas = cc[0].number_input("Granjas en la zona", 1, 1000, int(n_def), step=1)
adopcion = cc[1].slider("Adopción", 5, 100, 10, step=5, format="%d %%")
imp = impacto_agregado(ag.energia_anual_kwh, ec.ahorro_anual_eur, int(n_granjas), adopcion / 100)
k = st.columns(3)
kpi(k[0], "green", "Energía limpia", f"{es(imp.energia_limpia_anual_kwh / 1000)} MWh", "al año")
kpi(k[1], "teal", "CO₂ evitado", f"{es(imp.co2_evitado_t_anio)} t", "al año")
kpi(k[2], "sol", "Queda en la zona", f"{es(imp.ahorro_agregado_eur_anio)} €", "al año")
