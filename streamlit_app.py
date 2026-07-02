"""Punto de entrada para Streamlit Cloud / `streamlit run streamlit_app.py`.

Ejecuta la UI con runpy en lugar de importarla: un `import` se cachea en
sys.modules, así que en el segundo rerun de Streamlit el cuerpo del módulo (los
widgets) no se volvía a ejecutar y la app quedaba en blanco. `run_module`
re-ejecuta el código en cada rerun, que es lo que Streamlit espera de su script.
"""
import runpy

runpy.run_module("app.ui.app", run_name="__main__")
