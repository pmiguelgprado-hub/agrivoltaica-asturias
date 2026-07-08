"""Portada — presenta el producto y mete al usuario en su escenario en un clic.

Las tarjetas de granja tipo calculan cifras REALES con el núcleo (Teverga, dato horneado,
sin red) y enlazan a Resumen con el escenario en la URL (infraestructura de It-14).
Los CTA y tarjetas son <a> nativos: control total del markup (pill + flecha anidada).
"""
import streamlit as st

from app.core.economics import consumo_granja
from app.core.solar import produccion_fv, ubicacion
from app.ui import croquis, scenario
from app.core.marca import SUBTITULO
from app.ui.theme import BRAND_A, BRAND_B, TAGLINE, es, foto_b64


def _preset(nombre: str, vacas: int) -> dict:
    """Escenario tipo en Teverga (horneado): kWp sugerido y cifras del núcleo real."""
    u = ubicacion("Teverga")
    yield_kwp = produccion_fv(1.0, u).yield_kwh_kwp
    kwp = min(100, max(3, round(consumo_granja(vacas) / yield_kwp)))
    inp = scenario.ScenarioInputs(
        ubic=u, loc_label="Teverga, Asturias", vacas=vacas, kwp=kwp, gcr=0.35,
        precio_compra=0.18, precio_excedente=0.06, ayuda_pct=40, premium_pct=60,
        consumo_anual=consumo_granja(vacas), pesos_carga=None, fuente_consumo="")
    r = scenario.compute(inp)
    return dict(nombre=nombre, vacas=vacas, kwp=kwp,
                ahorro=r.ec.ahorro_anual_eur, area=r.ag.area_terreno_m2,
                href=f"/resumen?loc=Teverga&vacas={vacas}&kwp={kwp}")


presets = [_preset("Granja pequeña", 20), _preset("Granja mediana", 40),
           _preset("Granja grande", 90)]
cards = "".join(
    f'<a class="preset anim a5" href="{p["href"]}" target="_self">'
    f'<div class="preset-in">'
    f'<div class="preset-n">{p["nombre"]}</div>'
    f'<div class="preset-d">{p["vacas"]} vacas · {p["kwp"]} kWp</div>'
    f'<div class="preset-v">{es(p["ahorro"])} €<span> / año</span></div>'
    f'<div class="preset-d">{es(p["area"])} m² de pérgola, pasto intacto</div>'
    f'<div class="preset-go">Ver esta granja <span class="flecha">→</span></div>'
    f'</div></a>'
    for p in presets)

st.markdown(
    f"""<div class="portada">
  <div class="anim a1"><span class="eyebrow">{SUBTITULO} · Asturias</span></div>
  <div class="hero-brand anim a1">{BRAND_A}<span>{BRAND_B}</span></div>
  <h1 class="hero-h1 anim a2">{TAGLINE}</h1>
  <p class="hero-sub anim a3">Calcula en dos minutos cuánto ahorra tu granja con placas
  elevadas sobre el prado, con el recurso solar real de tu ubicación y cada cifra con su
  fuente. Guarda las granjas de tu zona en una cartera, síguelas en un cuadro de mando y
  llévate el estudio a tu CRM o ERP.</p>
  <div class="cta-row anim a3">
    <a class="cta" href="/resumen" target="_self">Calcula tu granja
      <span class="cta-ico">→</span></a>
    <a class="cta cta-sec" href="/cartera" target="_self">Gestiona tu comunidad
      <span class="cta-ico">→</span></a>
  </div>
</div>
<div class="stage-shell anim a4"><div class="stage">
  <div class="nube n1"></div><div class="nube n2"></div>
  <div class="croq">{croquis.pergola_svg(65.0)}</div>
</div></div>
<div class="photo-band anim a4">
  <img src="data:image/jpeg;base64,{foto_b64('picos-de-europa-cornisa.jpg')}"
       alt="Prado de alta montaña en los Picos de Europa, cornisa cantábrica asturiana"
       loading="lazy"/>
  <div class="photo-cap">Picos de Europa · cornisa cantábrica</div>
</div>
<div class="hero-sec anim a5">Tres granjas tipo, calculadas con datos reales de
Asturias. Toca una y ajústala a la tuya.</div>
<div class="preset-row">{cards}</div>
<div class="pasos anim a6">
  <div class="paso"><b>1</b>Elige tu concejo o busca tu pueblo</div>
  <div class="paso"><b>2</b>Ajusta vacas, placas y precios</div>
  <div class="paso"><b>3</b>Guarda tu cartera y llévate el informe</div>
</div>""", unsafe_allow_html=True)
