"""Ventana Informe — descarga de la memoria + marco legal. El uploader vive en la barra
"Tus datos" (popover Granja)."""
import streamlit as st

from app.ui.theme import header, sech, subc, es
from app.core.informe import DatosInforme, informe_html
from app.core.impacto import impacto_agregado, GRANJAS_LECHE_CONCEJO
from app.core.legal import MARCO_LEGAL, ESTADOS

res = st.session_state["res"]
ec, inp, ag, sc = res.ec, res.inp, res.ag, res.sc

header("Informe", "Memoria imprimible, datos propios y marco legal.")

preset = next((c for c in GRANJAS_LECHE_CONCEJO if c in inp.loc_label), None)
n_def = GRANJAS_LECHE_CONCEJO.get(preset, 30)
imp = impacto_agregado(ag.energia_anual_kwh, ec.ahorro_anual_eur, int(n_def), 0.10)

datos = DatosInforme(
    vacas=inp.vacas, kwp=float(inp.kwp), gcr=inp.gcr, ubicacion=inp.loc_label,
    energia_anual_kwh=ag.energia_anual_kwh, yield_kwh_kwp=res.yield_kwp,
    area_m2=ag.area_terreno_m2, luz_pasto_pct=ag.transmitancia_pasto * 100, ler=ag.ler,
    consumo_anual_kwh=ec.consumo_anual_kwh, autoconsumo_pct=sc.fraccion_autoconsumo * 100,
    cobertura_pct=ec.cobertura_demanda * 100, ahorro_anual_eur=ec.ahorro_anual_eur,
    capex_eur=ec.capex_eur, payback_anios=ec.payback_anios,
    payback_ayuda_anios=ec.payback_con_ayuda_anios, lcoe_eur_kwh=ec.lcoe_eur_kwh,
    thi=res.thi_valor, thi_nivel=res.thi_nivel,
    precio_red_eur_kwh=inp.precio_compra,
    impacto_granjas=int(imp.granjas_adoptan), impacto_mwh=imp.energia_limpia_anual_kwh / 1000,
    impacto_co2_t=imp.co2_evitado_t_anio, impacto_ahorro_eur=imp.ahorro_agregado_eur_anio,
    impacto_concejo=inp.loc_label,
)

sech("Memoria imprimible")
subc("El informe recoge todas las cifras de tu escenario con sus fuentes, listo para "
     "imprimir, guardar o adjuntar a una solicitud de ayuda.")
st.download_button("Descargar informe (HTML)", data=informe_html(datos),
                   file_name=f"cera_{inp.vacas}vacas_{inp.kwp}kWp.html",
                   mime="text/html", type="primary")
st.caption("¿Lo necesitas en PDF para adjuntarlo? Abre el archivo descargado en tu "
           "navegador, pulsa Imprimir (Ctrl+P) y elige «Guardar como PDF». Sale paginado "
           "y con márgenes, sin instalar nada.")
st.caption(f"Fuente del consumo: {inp.fuente_consumo}. Sube tu factura/CSV en "
           "Granja (barra Tus datos) para afinar con tus datos reales.")

sech("Marco legal y ayudas")
subc("Cada punto enlaza a su fuente oficial. La rentabilidad del sistema se calcula sin "
     "ayudas; las ayudas se enseñan aparte, como mejora.")
for it in MARCO_LEGAL:
    etiqueta, color = ESTADOS[it.estado]
    st.markdown(
        f'<div style="margin:.65rem 0 .9rem"><b>{it.tema}</b> '
        f'<span style="color:{color};font-size:.8rem;font-weight:600">· {etiqueta}</span><br>'
        f'<span style="font-size:.92rem">{it.resumen}</span><br>'
        f'<span class="srcnote">{it.norma} · <a href="{it.fuente_url}">{it.fuente_label}</a>'
        '</span></div>', unsafe_allow_html=True)
