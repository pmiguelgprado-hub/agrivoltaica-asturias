"""Ventana Cartera de granjas — la comunidad como pipeline (patrón CRM de mercado).

Cada granja guardada es una ficha con estado de avance (prospecto → estudio → propuesta
→ instalada). La tabla se edita en línea, y la cartera se exporta en los formatos que ya
usa la industria: JSON propio (guardar/cargar), CSV de negocios (CRM: HubSpot/Odoo CRM)
y CSV de líneas de presupuesto (ERP: Odoo/Holded). Sin base de datos: la cartera vive en
la sesión y en el archivo que descargas.
"""
import streamlit as st

from app.core.cartera import (GranjaCartera, ESTADOS_CARTERA, a_json, de_json,
                              agregados, csv_crm, csv_erp)
from app.core.economics import consumo_granja
from app.ui import scenario
from app.ui.theme import header, kpi, sech, subc, es

header("Cartera de granjas",
       "Guarda cada granja que estudias y sigue su avance, como en un CRM.")

cartera: list[GranjaCartera] = st.session_state.setdefault("cartera", [])
res = st.session_state["res"]
ec, inp, ag = res.ec, res.inp, res.ag

sech("Añadir la granja del escenario")
subc("La granja que tienes ahora en la barra Tus datos, con sus cifras calculadas.")
c = st.columns([3, 2, 1])
nombre = c[0].text_input("Nombre de la granja",
                         value=f"Granja en {inp.loc_label.split(',')[0]}",
                         help="Como la conoces tú: casa, familia o paraje.")
estado_nuevo = c[1].selectbox("Estado", ESTADOS_CARTERA, index=0,
                              help="Fase del estudio, como en un CRM comercial.")
if c[2].button("Guardar", type="primary", width="stretch"):
    cartera.append(GranjaCartera(
        nombre=nombre.strip() or "Granja sin nombre", ubicacion=inp.loc_label,
        vacas=inp.vacas, kwp=float(inp.kwp), estado=estado_nuevo,
        ahorro_anual_eur=ec.ahorro_anual_eur, capex_eur=ec.capex_eur,
        payback_anios=ec.payback_con_ayuda_anios,
        energia_anual_kwh=ag.energia_anual_kwh, area_m2=ag.area_terreno_m2))
    st.rerun()

if not cartera:
    st.markdown(
        '<div class="verdict">Tu cartera está vacía. Ajusta una granja en la barra '
        '<b>Tus datos</b> y pulsa <b>Guardar</b>: aquí verás todas las granjas de tu '
        'comunidad, su estado y sus números, y podrás llevártelas a tu CRM o ERP.</div>',
        unsafe_allow_html=True)
    if st.button("Cargar comunidad de ejemplo",
                 help="Tres granjas tipo en concejos asturianos, calculadas con el "
                      "núcleo real (datos PVGIS horneados, sin red)."):
        from app.core.solar import ubicacion, produccion_fv
        for nom, concejo, vacas, est in [("Casa Xuan", "Tineo", 40, "Estudio"),
                                         ("La Braña", "Teverga", 90, "Propuesta"),
                                         ("El Requexu", "Grado", 20, "Prospecto")]:
            u = ubicacion(concejo)
            kwp = min(100, max(3, round(consumo_granja(vacas) /
                                        produccion_fv(1.0, u).yield_kwh_kwp)))
            i = scenario.ScenarioInputs(
                ubic=u, loc_label=f"{concejo}, Asturias", vacas=vacas, kwp=kwp,
                gcr=0.35, precio_compra=0.18, precio_excedente=0.06, ayuda_pct=40,
                premium_pct=60, consumo_anual=consumo_granja(vacas),
                pesos_carga=None, fuente_consumo="")
            r = scenario.compute(i)
            cartera.append(GranjaCartera(
                nombre=nom, ubicacion=f"{concejo}, Asturias", vacas=vacas,
                kwp=float(kwp), estado=est, ahorro_anual_eur=r.ec.ahorro_anual_eur,
                capex_eur=r.ec.capex_eur, payback_anios=r.ec.payback_con_ayuda_anios,
                energia_anual_kwh=r.ag.energia_anual_kwh,
                area_m2=r.ag.area_terreno_m2))
        st.rerun()
else:
    a = agregados(cartera)
    k = st.columns(4)
    kpi(k[0], "green", "Granjas", es(a.n_granjas), "en la cartera")
    kpi(k[1], "g2", "Potencia total", f"{es(a.kwp_total)} kWp", "sobre pradera")
    kpi(k[2], "sol", "Ahorro conjunto", f"{es(a.ahorro_total_eur)} €", "al año")
    kpi(k[3], "teal", "CO₂ evitado", f"{es(a.co2_evitado_t_anio, 1)} t", "al año")

    sech("Las granjas")
    subc("Edita el estado o las notas en la propia tabla; borra filas con la papelera.")
    filas = [{"_id": i, "Granja": g.nombre, "Ubicación": g.ubicacion, "Vacas": g.vacas,
              "kWp": g.kwp, "Estado": g.estado,
              "Ahorro €/año": round(g.ahorro_anual_eur),
              "Retorno (años)": round(g.payback_anios, 1),
              "Inversión €": round(g.capex_eur), "Notas": g.notas}
             for i, g in enumerate(cartera)]
    editado = st.data_editor(
        filas, num_rows="dynamic", width="stretch", hide_index=True,
        column_config={
            "_id": None,                   # clave interna: casa cada fila con su granja
            "Estado": st.column_config.SelectboxColumn(options=ESTADOS_CARTERA,
                                                       required=True),
            "Granja": st.column_config.TextColumn(required=True),
            "Vacas": st.column_config.NumberColumn(disabled=True),
            "kWp": st.column_config.NumberColumn(disabled=True, format="%g"),
            "Ahorro €/año": st.column_config.NumberColumn(disabled=True),
            "Retorno (años)": st.column_config.NumberColumn(disabled=True),
            "Inversión €": st.column_config.NumberColumn(disabled=True),
            "Ubicación": st.column_config.TextColumn(disabled=True),
        })
    # La tabla es la verdad visible: nombre/estado/notas vuelven a la cartera y las
    # filas borradas desaparecen. Las filas nuevas a mano se ignoran (sin cálculo).
    orig = {i: g for i, g in enumerate(cartera)}
    nueva = []
    for fila in editado:
        g = orig.get(fila.get("_id"))
        if g is None:
            continue
        g.nombre = str(fila.get("Granja") or g.nombre)
        g.estado = fila.get("Estado") or g.estado
        g.notas = str(fila.get("Notas") or "")
        nueva.append(g)
    st.session_state["cartera"] = nueva

    sech("Llévatela a tus herramientas")
    subc("Los mismos formatos de importación que usan las herramientas de mercado: "
         "negocios para tu CRM (HubSpot, Odoo CRM) y líneas de presupuesto para tu "
         "ERP (Odoo, Holded).")
    d = st.columns(3)
    d[0].download_button("Guardar cartera (JSON)", data=a_json(cartera),
                         file_name="cera_cartera.json", mime="application/json",
                         width="stretch")
    d[1].download_button("Negocios para CRM (CSV)", data=csv_crm(cartera),
                         file_name="cera_crm_negocios.csv", mime="text/csv",
                         width="stretch")
    d[2].download_button("Presupuestos para ERP (CSV)", data=csv_erp(cartera),
                         file_name="cera_erp_presupuestos.csv", mime="text/csv",
                         width="stretch")

sech("Recuperar una cartera guardada")
up = st.file_uploader("Cartera en JSON", type=["json"],
                      help="El archivo que descargaste con Guardar cartera.")
if up is not None:
    try:
        st.session_state["cartera"] = de_json(up.getvalue().decode("utf-8"))
        st.success(f"Cartera cargada: {len(st.session_state['cartera'])} granjas.")
    except Exception:
        st.error("Ese archivo no parece una cartera guardada por esta app.")
