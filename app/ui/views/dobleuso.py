"""Ventana Doble uso — pasto y energía a la vez: suelo, luz y confort del ganado."""
import streamlit as st

from app.ui import charts
from app.ui.theme import header, kpi, sech, subc, es

res = st.session_state["res"]
ag = res.ag

header("Doble uso", "Pasto y energía a la vez: suelo, luz y confort del ganado.")

sech("Uso del suelo")
subc("El pasto sigue ahí: las placas elevadas dejan pasar luz y dan refugio.")
luz_pct = ag.transmitancia_pasto * 100
st.plotly_chart(charts.split_bar(luz_pct, "Pasto con luz", "Sombra de placa",
                                 "Reparto de luz en la franja con placas"),
                use_container_width=True)
c = st.columns(3)
kpi(c[0], "green", "Doble uso (LER)", f"{es(ag.ler, 2)}×", "índice técnico")
kpi(c[1], "teal", "Prado ocupado", f"{es(ag.area_terreno_m2)} m²", f"por {res.inp.kwp} kWp")
kpi(c[2], "sol", "Luz al pasto", f"{es(luz_pct)} %", "transmitancia")

sech("Confort del ganado", "sol")
col = st.columns(2)
with col[0]:
    st.plotly_chart(charts.gauge_thi(res.thi_valor), use_container_width=True)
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
