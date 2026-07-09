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
from app.ui.theme import BRAND_A, BRAND_B, TAGLINE, VERDE, es, foto_b64

CONCEJOS = ("Tineo", "Cangas del Narcea", "Somiedo", "Teverga", "Grado")

_ICO_SOL_PASTO = (
    f'<svg viewBox="0 0 26 26" width="24" height="24">'
    f'<circle cx="13" cy="9" r="4.2" fill="none" stroke="{VERDE}" stroke-width="1.8"/>'
    f'<g stroke="{VERDE}" stroke-width="1.8" stroke-linecap="round">'
    f'<line x1="8" y1="19" x2="8" y2="23"/><line x1="13" y1="19" x2="13" y2="23"/>'
    f'<line x1="18" y1="19" x2="18" y2="23"/></g></svg>')
_ICO_RELEVO = (
    f'<svg viewBox="0 0 26 26" width="24" height="24">'
    f'<path d="M 19 7.5 A 8 8 0 1 1 16.8 4.3" fill="none" stroke="{VERDE}" '
    f'stroke-width="1.8" stroke-linecap="round"/>'
    f'<path d="M 20 2 L 20 7.5 L 14.6 6.6 Z" fill="{VERDE}"/></svg>')
_ICO_RAYO = (
    f'<svg viewBox="0 0 26 26" width="24" height="24">'
    f'<path d="M14 2 L6 14 L12 14 L10 24 L20 10 L14 10 Z" fill="{VERDE}"/></svg>')

BENEFICIOS = (
    (f'<span style="font-family:\'Space Grotesk\',sans-serif;font-weight:700;'
     f'font-size:1.3rem;color:{VERDE}">€</span>', "Ahorro",
     "Reduce la factura eléctrica con el recurso solar real de tu finca."),
    (_ICO_SOL_PASTO, "Doble uso",
     "El pasto sigue debajo: pasan las vacas y el tractor, sin perder terreno."),
    (_ICO_RELEVO, "Relevo generacional",
     "Un ingreso extra que ayuda a que la próxima generación se quede en la granja."),
    (_ICO_RAYO, "Autonomía",
     "Produces tu propia electricidad: menos dependencia de precios que no controlas."),
)

FAQS = (
    ("¿Tengo que retirar el pasto para poner las placas?",
     "No. La pérgola eleva los paneles sobre el terreno: el pasto sigue debajo y las "
     "vacas y el tractor pasan igual."),
    ("¿De dónde salen los números?",
     "Del recurso solar real de tu ubicación (PVGIS, la base de datos oficial de la "
     "Comisión Europea) y de tu consumo. Cada cifra del informe cita su fuente."),
    ("¿Y si mi concejo no está en la lista?",
     "Puedes buscar cualquier ubicación de Asturias: el cálculo se hace en vivo con "
     "PVGIS para ese punto exacto."),
    ("¿Qué ayudas puedo pedir?",
     "El estudio distingue entre lo que ya se amortiza sin ayudas y lo que aportan las "
     "subvenciones de modernización y la prima de jóvenes agricultores, con su norma y "
     "fuente oficial citadas en Informe."),
    ("¿Esto sustituye el proyecto de un instalador?",
     "No: es un estudio de viabilidad para decidir con datos. El proyecto de detalle y "
     "la instalación corresponden a un instalador autorizado."),
    ("¿Se guardan mis datos en algún servidor?",
     "Viven en tu sesión del navegador, no en una base de datos: la cartera se guarda "
     "como archivo tuyo (JSON) cuando tú lo pides."),
)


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

benef_html = "".join(
    f'<div class="benef"><div class="benef-ico">{ico}</div>'
    f'<div class="benef-t">{t}</div><div class="benef-d">{d}</div></div>'
    for ico, t, d in BENEFICIOS)

concejos_html = "".join(f'<span class="concejo-chip">{c}</span>' for c in CONCEJOS)

servicios_html = "".join(
    f'<div><div class="serv-n">{n}</div><div class="serv-t">{t}</div>'
    f'<div class="serv-d">{d}</div></div>'
    for n, t, d in (
        ("01", "Calcula", "Producción solar real de tu ubicación (PVGIS), autoconsumo "
                           "hora a hora y economía a 25 años."),
        ("02", "Compara y decide", "Tu escenario frente a una variante: tamaño, ayuda, "
                                    "sobrecoste. Cada cifra con su fuente."),
        ("03", "Gestiona la comunidad", "Cartera de granjas, cuadro de mando y "
                                         "exportación a tu CRM o ERP."),
    ))

faq_html = "".join(
    f'<details class="faq-item"><summary>{q}<span class="faq-ico">+</span></summary>'
    f'<div class="faq-a">{a}</div></details>'
    for q, a in FAQS)

titular = TAGLINE.replace(
    "compartida", '<span class="mark">compartida</span>')

st.markdown(
    f"""<div class="hero-grid">
<div class="portada">
  <div class="anim a1"><span class="eyebrow">{SUBTITULO} · Asturias</span></div>
  <div class="hero-brand anim a1">{BRAND_A}<span>{BRAND_B}</span></div>
  <h1 class="hero-h1 anim a2">{titular}</h1>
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
<div class="hero-visual anim a4">
<div class="stage-shell"><div class="stage">
  <div class="nube n1"></div><div class="nube n2"></div>
  <div class="croq">{croquis.pergola_svg(65.0)}</div>
</div></div>
</div>
</div>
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
</div>
<div class="band band-mint">
  <div class="band-inner">
    <div class="band-h">Lo que gana tu <span class="ital">granja</span></div>
    <div class="band-sub">Beneficios de elevar las placas sobre el pasto, no de
    sustituirlo.</div>
    <div class="benef-grid">{benef_html}</div>
  </div>
</div>
<div class="band">
  <div class="band-inner">
    <div class="band-h">Datos verificados en tu zona</div>
    <div class="band-sub">Recurso solar comprobado con PVGIS en estos concejos
    ganaderos — y cálculo en vivo para cualquier otra ubicación de Asturias.</div>
    <div class="concejos">{concejos_html}</div>
  </div>
</div>
<div class="band band-mint">
  <div class="band-inner">
    <div class="band-h">Qué hace <span class="ital">{BRAND_A}{BRAND_B}</span></div>
    <div class="serv-grid">{servicios_html}</div>
  </div>
</div>
<div class="band">
  <div class="band-inner">
    <div class="band-h">Resolvemos tus dudas</div>
    <div class="band-sub">Sobre el estudio, los datos y lo que hace falta para dar
    el siguiente paso.</div>
    <div class="faq">{faq_html}</div>
  </div>
</div>
<div class="band band-mint">
  <div class="band-inner">
    <div class="manif">
      <div class="manif-q">El <span>pasto</span> no se retira.<br/>Se comparte
      con el sol.</div>
    </div>
  </div>
</div>""", unsafe_allow_html=True)
