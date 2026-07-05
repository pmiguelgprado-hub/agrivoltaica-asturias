"""Ventana Doble uso — pasto y energía a la vez: suelo, luz y confort del ganado."""
import streamlit as st

from app.ui import charts, croquis
from app.ui.theme import header, kpi, sech, subc, es

res = st.session_state["res"]
ag = res.ag

header("Doble uso", "Pasto y energía a la vez: suelo, luz y confort del ganado.")

sech("Cómo es la instalación")
subc("Una pérgola: postes y placas en alto, con el prado intacto debajo.")
luz_pct = ag.transmitancia_pasto * 100
# Envuelto en un div: markdown solo respeta el SVG dentro de un bloque HTML conocido.
st.markdown(f'<div class="croq-tec">{croquis.pergola_svg(luz_pct)}</div>',
            unsafe_allow_html=True)

sech("Uso del suelo")
subc("El pasto sigue ahí: las placas elevadas dejan pasar luz y dan refugio.")
st.plotly_chart(charts.split_bar(luz_pct, "Pasto con luz", "Sombra de placa",
                                 "Reparto de luz en la franja con placas"),
                width="stretch")
c = st.columns(3)
kpi(c[0], "green", "Doble uso (LER)", f"{es(ag.ler, 2)}×", "índice técnico")
kpi(c[1], "teal", "Prado ocupado", f"{es(ag.area_terreno_m2)} m²", f"por {res.inp.kwp} kWp")
kpi(c[2], "sol", "Luz al pasto", f"{es(luz_pct)} %", "transmitancia")
ganancia = (ag.ler - 1) * 100
subc(f"El LER (Land Equivalent Ratio) compara el doble uso con separar los dos usos: "
     f"un LER de {es(ag.ler, 2)} significa que esta finca rinde un {es(ganancia)} % más "
     f"(pasto y electricidad juntos) que dividiendo el terreno en una parcela solo de "
     f"pasto y otra solo de placas.")

sech("Confort del ganado", "sol")
col = st.columns(2)
with col[0]:
    st.plotly_chart(charts.gauge_thi(res.thi_valor), width="stretch")
    st.caption(f"Nivel **{res.thi_nivel}**. Clima oceánico: el beneficio principal es refugio "
               "de lluvia y viento, no sombra anti-calor.")
with col[1]:
    st.markdown("**Beneficio agronómico**")
    st.markdown(
        """
| | |
|---|---:|
| Refugio lluvia / viento | Sí |
| Sombra en olas de calor | Puntual |
| Pérdida de pasto | ≈ 0 |
| Geometría | Pérgola 4 m |
""")
