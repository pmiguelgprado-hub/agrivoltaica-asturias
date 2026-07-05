"""Ventana Recurso y mercado — recurso solar (PVGIS, cualquier ubicación) + precio."""
import streamlit as st

from app.ui import charts
from app.ui.theme import header, kpi, sech, subc, es

res = st.session_state["res"]
ubic, prod, inp = res.ubic, res.prod, res.inp

header("Recurso y mercado", "Recurso solar de tu ubicación (PVGIS) y precio de la electricidad.")

sech("Recurso solar de tu ubicación", "sol")
subc("Irradiación y firma horaria calculadas con PVGIS para tus coordenadas. Funciona en "
     "cualquier sitio; los concejos de Asturias usan datos ya verificados.")
mensual = prod.energia_mensual_kwh
estacionalidad = (max(mensual) / min(mensual)) if min(mensual) > 0 else 0.0
c = st.columns(4)
kpi(c[0], "sol", "Productividad", f"{es(res.yield_kwp)}", "kWh/kWp·año")
kpi(c[1], "sol", "Irradiación POA", f"{es(ubic.poa_anual)}", "kWh/m²·año")
kpi(c[2], "teal", "PR estimado", f"{es(prod.performance_ratio * 100)} %", "rendimiento")
kpi(c[3], "g2", "Estacionalidad", f"{es(estacionalidad, 1)}×", "mejor mes frente a peor")

st.plotly_chart(charts.firma_heat(res.matriz), width="stretch")

col = st.columns(2)
with col[0]:
    st.plotly_chart(charts.mensual_bars(prod.energia_mensual_kwh), width="stretch")
with col[1]:
    st.markdown("**Detalle del recurso (tu ubicación)**")
    def _f(v, suf="", dec=0):
        return f"{es(v, dec)}{suf}" if v is not None else "—"
    if ubic.lat is not None and ubic.lon is not None:
        coords = (f"{es(abs(ubic.lat), 2)}° {'N' if ubic.lat >= 0 else 'S'} · "
                  f"{es(abs(ubic.lon), 2)}° {'E' if ubic.lon >= 0 else 'O'}")
    else:
        coords = "—"
    st.markdown(
        f"""
| | |
|---|---:|
| Coordenadas | {coords} |
| Inclinación óptima | {_f(ubic.slope, '°')} |
| Orientación | Sur (0°) |
| Pérdidas de sistema | {_f(ubic.perdidas_pct, ' %', 0)} |
| Temperatura ambiente | {'estimada (regional)' if ubic.tamb_estimada else 'incluida'} |
| Fuente | {ubic.fuente or 'PVGIS v5.2'} |
""")

# El mapa va a lo ancho: equilibra la fila de columnas y luce la finca.
if ubic.lat is not None and ubic.lon is not None:
    st.markdown("**Tu finca en el mapa**")
    # la atribución © OpenStreetMap va integrada en el propio mapa
    st.plotly_chart(charts.mapa_ubicacion(ubic.lat, ubic.lon, res.inp.loc_label),
                    width="stretch", config={"scrollZoom": False})

sech("Precio de la electricidad", "teal")
subc("El precio lo fijas tú (panel lateral), traído de tu factura. Damos una referencia "
     "oficial como punto de partida.")
p = st.columns(3)
kpi(p[0], "green", "Precio compra", f"{es(inp.precio_compra, 2)} €", "por kWh (lo metes tú)")
kpi(p[1], "sol", "Excedente", f"{es(inp.precio_excedente, 2)} €", "por kWh vertido")
spread = inp.precio_compra / inp.precio_excedente if inp.precio_excedente > 0 else 0
kpi(p[2], "teal", "Compra frente a vertido", f"{es(spread, 1)}×", "sale a cuenta autoconsumir")
st.markdown(
    '<div class="srcnote"><b>Referencia oficial:</b> el precio medio final del mercado '
    'eléctrico fue de 83,45 €/MWh en 2025, un 9,4 % más que en 2024 '
    '(<a href="https://www.sistemaelectrico-ree.es/es/informe-del-sistema-electrico/mercados/'
    'precio-medio-final">Red Eléctrica, Informe del sistema eléctrico</a>, datos provisionales '
    'a enero de 2026). Ese es el coste de la energía sola: tu precio de compra añade peajes, '
    'cargos e impuestos, así que tómalo de tu factura. El excedente se compensa cerca del '
    'precio de mercado horario; puedes consultar el valor de hoy en el '
    '<a href="https://www.esios.ree.es/es/pvpc">PVPC de ESIOS</a>. El cálculo usa siempre '
    'los precios que tú metes en el panel lateral.</div>',
    unsafe_allow_html=True)
