"""Tests de humo de la UI (AppTest de Streamlit, sin navegador).

No prueban el aspecto, sino que la app entera corre sin excepción y que la
interacción clave (aplicar el kWp óptimo, presets de tamaño) hace lo que dice.
"""
from streamlit.testing.v1 import AppTest


def _app() -> AppTest:
    at = AppTest.from_file("streamlit_app.py", default_timeout=60)
    at.run()
    assert not at.exception, at.exception
    return at


def test_app_corre_sin_excepcion():
    at = _app()
    # KPIs y pestañas montadas: hay bastantes gráficos y algún botón.
    assert at.session_state["kwp"] > 0
    assert at.session_state["vacas"] == 40


def test_boton_optimo_aplica_kwp_recomendado():
    at = _app()
    kwp_antes = at.session_state["kwp"]
    botones = [b for b in at.button if "óptimo" in str(b.label)]
    assert botones, "botón de óptimo no encontrado"
    botones[0].click().run()
    assert not at.exception, at.exception
    assert at.session_state["kwp"] != kwp_antes
    # Tras aplicarlo, la elección coincide con el óptimo y el botón desaparece.
    assert not [b for b in at.button if "óptimo" in str(b.label)]


def test_preset_de_tamano_cambia_vacas():
    at = _app()
    presets = [p for p in at.get("button_group") if p.key == "preset_granja"]
    assert presets, "selector de presets no encontrado"
    presets[0].set_value("Grande · 80 vacas")
    at.run()
    assert not at.exception, at.exception
    assert at.session_state["vacas"] == 80
