"""Punto de entrada para Streamlit Cloud / `streamlit run streamlit_app.py`.

Ejecuta el módulo de UI FRESCO en cada rerun. Un `import` normal se cachea en
sys.modules: solo pintaría la primera sesión del proceso y dejaría en blanco las
siguientes (y los reruns). runpy no cachea el módulo de UI.
"""
import runpy

runpy.run_module("app.ui.app", run_name="__main__")
