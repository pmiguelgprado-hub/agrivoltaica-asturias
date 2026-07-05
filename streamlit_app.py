"""Punto de entrada — app multi-página con navegación superior (st.navigation top).

Recurso solar para CUALQUIER ubicación (PVGIS en vivo + presets horneados de Asturias).
El usuario mete todos sus datos en la barra horizontal "Tus datos" que corre bajo la
navegación en todas las páginas menos la portada. Núcleo de cálculo intacto en app/core/.
"""
import streamlit as st

from app.ui import theme, scenario

st.set_page_config(
    page_title=f"{theme.BRAND} · Agrivoltaica ganadera", layout="wide",
    menu_items={"About": f"{theme.BRAND}: {theme.TAGLINE}. Calculadora de agrivoltaica "
                         "ganadera con datos PVGIS y fuentes oficiales citadas."})
theme.inject()

page = st.navigation({
    "": [st.Page("app/ui/views/inicio.py", title="Inicio", default=True),
         st.Page("app/ui/views/resumen.py", title="Resumen")],
    "Estudio": [st.Page("app/ui/views/recurso.py", title="Recurso y mercado"),
                st.Page("app/ui/views/economia.py", title="Economía"),
                st.Page("app/ui/views/dobleuso.py", title="Doble uso"),
                st.Page("app/ui/views/comparar.py", title="Comparar")],
    "Comunidad": [st.Page("app/ui/views/cartera.py", title="Cartera de granjas"),
                  st.Page("app/ui/views/cuadro.py", title="Cuadro de mando")],
    "Informe": [st.Page("app/ui/views/informe.py", title="Informe")],
}, position="top")

# Escenario global (barra "Tus datos") — corre antes de cada página menos la portada,
# que va limpia. compute() 1×, compartido vía session_state.
if page.title != "Inicio":
    _inp = scenario.render_toolbar()
    st.session_state["res"] = scenario.compute(_inp)

page.run()
theme.footer()
