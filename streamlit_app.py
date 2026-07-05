"""Punto de entrada — app multi-página (st.navigation).

Recurso solar para CUALQUIER ubicación (PVGIS en vivo + presets horneados de Asturias).
El usuario mete todos sus datos en el panel lateral. Núcleo de cálculo intacto en app/core/.
"""
import streamlit as st

from app.ui import theme, scenario

st.set_page_config(
    page_title=f"{theme.BRAND} · Agrivoltaica ganadera", layout="wide",
    menu_items={"About": f"{theme.BRAND}: {theme.TAGLINE}. Calculadora de agrivoltaica "
                         "ganadera con datos PVGIS y fuentes oficiales citadas."})
theme.inject()

# Escenario global (sidebar) — corre antes de cada página. Cómputo una vez, compartido.
_inp = scenario.render_sidebar()
st.session_state["res"] = scenario.compute(_inp)

page = st.navigation([
    st.Page("app/ui/views/inicio.py", title="Inicio", default=True),
    st.Page("app/ui/views/resumen.py", title="Resumen"),
    st.Page("app/ui/views/recurso.py", title="Recurso y mercado"),
    st.Page("app/ui/views/economia.py", title="Economía"),
    st.Page("app/ui/views/dobleuso.py", title="Doble uso"),
    st.Page("app/ui/views/comparar.py", title="Comparar"),
    st.Page("app/ui/views/informe.py", title="Informe"),
])
page.run()
theme.footer()
