"""Ventana Economía — inversión, retorno y flujo de caja a 25 años."""
import streamlit as st

from app.core.economics import sensibilidad_payback
from app.ui import charts
from app.ui.theme import header, kpi, sech, subc, es

res = st.session_state["res"]
ec, fc, inp = res.ec, res.fc, res.inp

header("Economía", "Inversión, retorno y coste de tu energía.")

c = st.columns(4)
kpi(c[0], "", "CAPEX", f"{es(ec.capex_eur)} €", f"pérgola +{inp.premium_pct} %")
kpi(c[1], "sol", "Payback simple", f"{es(ec.payback_anios, 1)}", "años, sin ayuda")
kpi(c[2], "g2", "Con ayuda", f"{es(ec.payback_con_ayuda_anios, 1)}", f"años, ayuda {inp.ayuda_pct} %")
kpi(c[3], "teal", "LCOE", f"{es(ec.lcoe_eur_kwh, 3)} €", "coste kWh propio")

sech("Retorno de la inversión")
st.plotly_chart(charts.cashflow_line(fc.acumulado_eur, fc.payback_anio), use_container_width=True)
st.caption("Incluye degradación del módulo (~0,5 %/año) y reemplazo del inversor (≈ año 12).")

col = st.columns(2)
with col[0]:
    frac_estructura = (1 + inp.premium_pct / 100 - 1) / (1 + inp.premium_pct / 100)
    frac_modulos = 1 - frac_estructura
    st.plotly_chart(charts.split_bar(frac_modulos * 100, "Módulos + inversor",
                                     "Estructura (pérgola)", "Reparto del CAPEX"),
                    use_container_width=True)
    st.markdown(
        f"""
| | |
|---|---:|
| Módulos + inversor | {es(frac_modulos * 100)} % |
| Estructura (pérgola) | {es(frac_estructura * 100)} % |
| OPEX anual (O&M) | {es(ec.opex_anual_eur)} € |
| Ayuda a fondo perdido | {es(ec.ayuda_eur)} € |
| Inversión neta | {es(ec.capex_eur - ec.ayuda_eur)} € |
""")
with col[1]:
    premiums, curvas = sensibilidad_payback(
        inp.kwp, res.ag.energia_anual_kwh, inp.vacas,
        precio_compra=inp.precio_compra, precio_excedente=inp.precio_excedente,
        fraccion_autoconsumo_override=res.sc.fraccion_autoconsumo,
        consumo_anual_override=inp.consumo_anual)
    st.plotly_chart(
        charts.sensibilidad_lines(premiums, curvas, inp.premium_pct, inp.ayuda_pct,
                                  ec.payback_con_ayuda_anios),
        use_container_width=True)
    st.markdown(
        '<div class="srcnote">El sobrecoste de la pérgola (altura de vacuno, ~4 m, cargas de '
        'viento) es la asunción más incierta del modelo: la literatura lo sitúa entre +50 y '
        '+100 % sobre una instalación en suelo. Por eso es un control del panel lateral y no '
        'un número fijo.</div>', unsafe_allow_html=True)
