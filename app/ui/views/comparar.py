"""Ventana Comparar — tu escenario frente a una variante (mismo prado, otros números).

La variante comparte ubicación, vacas y consumo con el escenario de la barra "Tus datos";
aquí solo se tocan las palancas de decisión (tamaño, ayuda, sobrecoste, precio).
"""
import dataclasses

import streamlit as st

from app.ui import charts, scenario
from app.ui.theme import header, sech, subc, es

res = st.session_state["res"]
inp = res.inp

header("Comparar", "Cambia una palanca y mira qué pasa: tu escenario frente a una variante.")

sech("La variante")
subc("Misma finca, mismas vacas y mismo consumo que tu escenario. Ajusta solo lo que "
     "quieres poner a prueba.")
c = st.columns(4)
kwp_b = c[0].slider("Potencia FV (kWp)", 3, 100, inp.kwp, step=1,
                    help="Prueba un sistema más grande o más pequeño que el actual.")
ayuda_b = c[1].slider("Ayuda a fondo perdido", 0, 65, inp.ayuda_pct, step=5, format="%d %%",
                      help="¿Y si no llega la ayuda, o llega mayor?")
pergola_b = c[2].slider("Sobrecoste pérgola", 30, 100, inp.premium_pct, step=5,
                        format="+%d %%",
                        help="La asunción más incierta del modelo: pruébala aquí.")
compra_b = c[3].number_input("Compra €/kWh", 0.05, 0.60, inp.precio_compra, step=0.01,
                             format="%.2f",
                             help="¿Y si la luz sube o baja de precio?")

inp_b = dataclasses.replace(inp, kwp=int(kwp_b), ayuda_pct=int(ayuda_b),
                            premium_pct=int(pergola_b), precio_compra=float(compra_b))
res_b = scenario.compute(inp_b)

igual = (int(kwp_b) == inp.kwp and int(ayuda_b) == inp.ayuda_pct
         and int(pergola_b) == inp.premium_pct and abs(compra_b - inp.precio_compra) < 1e-9)


def _fila(nombre: str, va: float, vb: float, unidad: str, dec: int,
          mejor_alto: bool) -> str:
    """Fila de la tabla A/B con delta semántico (verde = la variante mejora)."""
    d = vb - va
    if abs(d) < 0.5 * 10 ** -dec:
        pill = '<span class="delta igual">igual</span>'
    else:
        mejora = (d > 0) == mejor_alto
        signo = "+" if d > 0 else "−"
        pill = (f'<span class="delta {"mejor" if mejora else "peor"}">'
                f'{signo}{es(abs(d), dec)} {unidad}</span>')
    return (f'<tr><td>{nombre}</td><td class="v">{es(va, dec)} {unidad}</td>'
            f'<td class="v">{es(vb, dec)} {unidad}</td><td>{pill}</td></tr>')


ec, ec_b = res.ec, res_b.ec
filas = [
    _fila("Ahorro al año", ec.ahorro_anual_eur, ec_b.ahorro_anual_eur, "€", 0, True),
    _fila("Se paga en (con ayuda)", ec.payback_con_ayuda_anios,
          ec_b.payback_con_ayuda_anios, "años", 1, False),
    _fila("Inversión neta", ec.capex_eur - ec.ayuda_eur,
          ec_b.capex_eur - ec_b.ayuda_eur, "€", 0, False),
    _fila("Tu kWh cuesta", ec.lcoe_eur_kwh, ec_b.lcoe_eur_kwh, "€", 3, False),
    _fila("Cubre tu consumo", ec.cobertura_demanda * 100,
          ec_b.cobertura_demanda * 100, "%", 0, True),
    _fila("Prado ocupado", res.ag.area_terreno_m2, res_b.ag.area_terreno_m2,
          "m²", 0, False),
]
st.markdown(
    '<div class="cmp-wrap"><table class="cmp"><thead><tr><th></th><th>Tu escenario</th>'
    '<th>Variante</th><th>Diferencia</th></tr></thead><tbody>'
    + "".join(filas) + "</tbody></table></div>",
    unsafe_allow_html=True)

if igual:
    subc("La variante es idéntica a tu escenario. Mueve una palanca de arriba para comparar.")
else:
    d_ahorro = ec_b.ahorro_anual_eur - ec.ahorro_anual_eur
    d_payback = ec_b.payback_con_ayuda_anios - ec.payback_con_ayuda_anios
    partes = []
    if abs(d_ahorro) >= 1:
        partes.append(f"ahorra <b>{es(abs(d_ahorro))} € {'más' if d_ahorro > 0 else 'menos'}</b> al año")
    if abs(d_payback) >= 0.05:
        partes.append(f"se paga <b>{es(abs(d_payback), 1)} años "
                      f"{'antes' if d_payback < 0 else 'después'}</b>")
    if partes:
        st.markdown(f'<div class="verdict">La variante {" y ".join(partes)}.</div>',
                    unsafe_allow_html=True)

sech("Flujo de caja, lado a lado")
st.plotly_chart(charts.cashflow_compare(res.fc.acumulado_eur, res_b.fc.acumulado_eur),
                width="stretch")
st.caption("Mismo horizonte y degradación que en Economía; la ayuda de cada escenario "
           "se descuenta el año 0.")
