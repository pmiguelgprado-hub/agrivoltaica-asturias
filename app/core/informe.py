"""Genera un informe imprimible (HTML autocontenido) del escenario calculado.

Sirve de memoria base para la beca y de hoja que el ganadero puede imprimir/compartir.
Función pura: recibe los resultados ya calculados y devuelve HTML. Sin dependencias de UI.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from app.core.legal import MARCO_LEGAL, ESTADOS
from app.core.marca import BRAND, TAGLINE, VERDE, PIZARRA, GRIS, LINEA, MUSGO


@dataclass
class DatosInforme:
    vacas: int
    kwp: float
    gcr: float
    ubicacion: str
    # solar / energía
    energia_anual_kwh: float
    yield_kwh_kwp: float
    # agrivoltaico
    area_m2: float
    luz_pasto_pct: float
    ler: float
    # economía
    consumo_anual_kwh: float
    autoconsumo_pct: float
    cobertura_pct: float
    ahorro_anual_eur: float
    capex_eur: float
    payback_anios: float
    payback_ayuda_anios: float
    lcoe_eur_kwh: float
    # confort
    thi: float
    thi_nivel: str
    # precio de red usado en el escenario (lo fija el usuario)
    precio_red_eur_kwh: float = 0.18
    # impacto de concejo (opcional)
    impacto_granjas: int = 0
    impacto_mwh: float = 0.0
    impacto_co2_t: float = 0.0
    impacto_ahorro_eur: float = 0.0
    impacto_concejo: str = ""


def _es(n: float, dec: int = 0) -> str:
    """Formato número español (miles con punto, decimales con coma)."""
    s = f"{n:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def _bloque_impacto(d: DatosInforme) -> str:
    """Bloque opcional de impacto en el concejo (solo si hay datos)."""
    if d.impacto_granjas <= 0:
        return ""
    return f"""<h2>Y si el concejo se suma</h2>
<p>Si unas {_es(d.impacto_granjas)} explotaciones de leche de {d.impacto_concejo} adoptaran
 el sistema, en conjunto generarían <b>{_es(d.impacto_mwh)} MWh</b> de energía limpia al año,
 evitarían unas <b>{_es(d.impacto_co2_t)} t de CO₂</b> anuales y dejarían cerca de
 <b>{_es(d.impacto_ahorro_eur)} €</b> al año en la economía del concejo. Es un escenario de
 adopción, no una promesa.</p>"""


def _barra_balance(d: DatosInforme) -> str:
    """Balance anual produce/consume en barras HTML (sin dependencias, imprime offline).

    Refuerza el mensaje honesto: en el año las cifras se parecen, pero no coinciden en el
    tiempo; por eso la cobertura instantánea (autoconsumo) es menor y el resto se compensa.
    """
    prod = max(0.0, d.energia_anual_kwh)
    cons = max(0.0, d.consumo_anual_kwh)
    mx = max(prod, cons, 1.0)
    return f"""<div class="bal">
 <div class="bal-row"><span class="bal-l">Produce al año</span>
  <span class="bal-track"><span class="bal-fill prod" style="width:{prod / mx * 100:.1f}%"></span></span>
  <span class="bal-v">{_es(prod)} kWh</span></div>
 <div class="bal-row"><span class="bal-l">Consume la granja</span>
  <span class="bal-track"><span class="bal-fill cons" style="width:{cons / mx * 100:.1f}%"></span></span>
  <span class="bal-v">{_es(cons)} kWh</span></div>
</div>
<p class="src">En el año el sistema produce y la granja consume cifras parecidas, pero no
 siempre a la vez: por eso {_es(d.autoconsumo_pct)} % se aprovecha en el momento
 (autoconsumo) y el resto se vierte a la red y se compensa.</p>"""


def _bloque_legal() -> str:
    """Marco legal y ayudas (citado en fuente oficial). Va en el informe, no en la app."""
    filas = []
    for it in MARCO_LEGAL:
        etiqueta, color = ESTADOS[it.estado]
        filas.append(
            f'<p style="margin:.55rem 0 .8rem"><b>{it.tema}</b> '
            f'<span style="color:{color};font-size:9.5pt;font-weight:600">· {etiqueta}</span><br>'
            f'<span style="font-size:11.5pt">{it.resumen}</span><br>'
            f'<span class="src">{it.norma} · '
            f'<a href="{it.fuente_url}">{it.fuente_label}</a></span></p>')
    return ("<h2>Marco legal y ayudas</h2>\n"
            '<p class="src">La rentabilidad se sostiene sin ayudas; las ayudas son un extra. '
            "Fuentes oficiales:</p>\n" + "\n".join(filas))


def informe_html(d: DatosInforme) -> str:
    """Construye el HTML imprimible del informe (identidad CERA, ver marca.py)."""
    hoy = date.today().isoformat()
    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<title>{BRAND} · Informe · {d.ubicacion}</title>
<style>
 /* Sin fuentes remotas: el informe debe verse igual sin conexión (imprimir en el pueblo). */
 @page {{ margin: 16mm; }}
 @media print {{ .noprint {{ display:none }} body {{ margin:0 auto }} }}
 /* Guardar como PDF conserva el verde de marca y la caja de veredicto (por defecto el
    navegador quita los fondos al imprimir y la memoria saldría descolorida). */
 body {{ font-family: 'Segoe UI', 'Helvetica Neue', system-ui, -apple-system, sans-serif; font-size: 12.5pt;
        color:{PIZARRA}; max-width: 800px; margin: 2rem auto; line-height: 1.55;
        padding: 0 1rem; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
 /* barra de acción (solo pantalla): un clic para el PDF de la solicitud */
 .actions {{ display:flex; align-items:center; gap:.9rem; flex-wrap:wrap; margin:0 0 1.6rem; }}
 .actions button {{ font: inherit; font-weight:600; color:#fff; background:{VERDE};
        border:none; border-radius:999px; padding:.55rem 1.2rem; cursor:pointer; }}
 /* balance anual produce/consume: barras HTML sin dependencias (offline) */
 .bal {{ margin:.6rem 0 .4rem; }}
 .bal-row {{ display:flex; align-items:center; gap:.7rem; margin:.35rem 0; }}
 .bal-l {{ flex:0 0 8.5rem; font-size:10.5pt; color:{GRIS}; }}
 .bal-track {{ flex:1; height:.85rem; background:{LINEA}; border-radius:999px; overflow:hidden; }}
 .bal-fill {{ display:block; height:100%; border-radius:999px; }}
 .bal-fill.prod {{ background:{VERDE}; }}
 .bal-fill.cons {{ background:{GRIS}; }}
 .bal-v {{ flex:0 0 6.5rem; text-align:right; font-size:11pt; font-weight:600;
        color:{PIZARRA}; font-variant-numeric: tabular-nums; }}
 .brand {{ font-size: 10pt; font-weight: 700; color:{VERDE}; text-transform: uppercase;
          letter-spacing: .12em; }}
 h1 {{ font-size: 23pt; margin:.15rem 0 0; letter-spacing:-.01em; }}
 .meta {{ color:{GRIS}; font-size: 10.5pt; margin:.3rem 0 1.4rem;
         border-bottom:1px solid {LINEA}; padding-bottom:.9rem; }}
 h2 {{ font-size: 10.5pt; font-weight: 700; color:{VERDE}; text-transform: uppercase;
      letter-spacing: .08em; margin: 1.6rem 0 .4rem; }}
 .verdict {{ background:{MUSGO}; border:1px solid #cfe6da; border-radius:.55rem;
            padding:.9rem 1.1rem; font-size: 12.5pt; }}
 .kpi {{ display:inline-block; min-width: 30%; margin:.35rem 1rem .35rem 0;
        font-size: 9.5pt; text-transform: uppercase; letter-spacing:.05em; color:{GRIS}; }}
 .kpi b {{ font-size: 17pt; color:{PIZARRA}; display:block; text-transform: none;
          letter-spacing:-.01em; font-variant-numeric: tabular-nums; }}
 .src {{ font-size: 9.5pt; color:{GRIS}; }}
 a {{ color:{VERDE}; }}
 .foot {{ margin-top:2rem; border-top:1px solid {LINEA}; padding-top:.7rem;
         font-size: 9.5pt; color:{GRIS}; }}
</style></head><body>
<div class="actions noprint">
 <button type="button" onclick="window.print()">Imprimir o guardar como PDF</button>
 <span class="src">Documento listo para adjuntar a la solicitud de ayuda.</span>
</div>
<div class="brand">{BRAND}</div>
<h1>{TAGLINE}</h1>
<p class="meta">Estudio de agrivoltaica ganadera · {d.ubicacion} · {hoy}</p>

<div class="verdict">Con <b>{_es(d.kwp)} kWp</b> de placas elevadas sobre el pasto, tu granja
 de <b>{d.vacas} vacas</b> en <b>{d.ubicacion}</b> ahorra <b>{_es(d.ahorro_anual_eur)} € al
 año</b>, cubre el <b>{_es(d.cobertura_pct)} %</b> de su electricidad y se recupera en
 <b>{_es(d.payback_ayuda_anios, 1)} años</b> con la ayuda. Y sin perder pasto: las vacas
 siguen pastando bajo las placas.</div>

<h2>Lo que produce y ahorra</h2>
<div class="kpi">Energía al año<b>{_es(d.energia_anual_kwh)} kWh</b></div>
<div class="kpi">Cubre tu gasto<b>{_es(d.cobertura_pct)} %</b></div>
<div class="kpi">Ahorro anual<b>{_es(d.ahorro_anual_eur)} €</b></div>
<div class="kpi">Inversión<b>{_es(d.capex_eur)} €</b></div>
<div class="kpi">Se paga en<b>{_es(d.payback_ayuda_anios,1)} años*</b></div>
<div class="kpi">Coste de tu kWh<b>{_es(d.lcoe_eur_kwh,3)} €</b></div>
<p class="src">*Con ayuda a fondo perdido. Sin ninguna ayuda: {_es(d.payback_anios,1)} años.
 Autoconsumo {_es(d.autoconsumo_pct)} % (calculado hora a hora). Precio de red del
 escenario: {_es(d.precio_red_eur_kwh, 2)} €/kWh.</p>

{_barra_balance(d)}

<h2>Y sigues teniendo pasto</h2>
<div class="kpi">Prado ocupado<b>{_es(d.area_m2)} m²</b></div>
<div class="kpi">Luz al pasto<b>{_es(d.luz_pasto_pct)} %</b></div>
<div class="kpi">Aprovechas la tierra<b>{_es(d.ler,2)}×</b></div>
<p>Solo se ocupa una esquina del prado: el resto sigue dando pasto y, bajo las placas
 elevadas, el ganado se resguarda de la lluvia y el viento. La ventaja no es optimizar el
 suelo sino un ingreso extra y refugio sin perder pradera. En la franja ocupada, el índice
 de doble uso (LER) es {_es(d.ler,2)}× (métrica técnica, no clave del proyecto).</p>

<h2>El ganado, a gusto</h2>
<p>En el verano asturiano el índice de estrés térmico (THI) ronda {_es(d.thi)}
 (estrés {d.thi_nivel}, no severo). El beneficio principal de la placa elevada aquí es
 el <b>refugio</b> de lluvia y viento, no la sombra contra el calor.</p>

{_bloque_impacto(d)}
{_bloque_legal()}
<h2>Fundamento técnico</h2>
<p class="src">Recurso solar: PVGIS v5.2 (JRC, Comisión Europea; metodología Huld et al.
 2012) con modelo de temperatura de célula NOCT, coeficiente de potencia γ y Performance
 Ratio (IEC 61724-1; Duffie &amp; Beckman, <i>Solar Engineering of Thermal Processes</i>).
 Autoconsumo simulado hora a hora cruzando la curva de ordeño con la curva solar
 (compensación simplificada del RD 244/2019). Economía: flujo de caja con degradación y
 reposición de inversor, payback y LCOE según la definición estándar IEA/NREL. Doble uso
 del suelo: GCR de diseño fotovoltaico y LER (Dupraz et al. 2011). Confort del ganado:
 índice THI (NRC 1971). P90 del recurso: variabilidad interanual de PVGIS con hipótesis
 normal (z = 1,282), práctica habitual de bancabilidad solar.</p>
<div class="foot"><b>{BRAND}</b> · {TAGLINE}. Fuentes: recurso solar de PVGIS v5.2 (JRC,
 Comisión Europea) · consumo 516 kWh/vaca·año (estudio Castilla y León) · CAPEX FV
 800-1.400 €/kWp (mercado ES 2026) · THI NRC 1971 · factor de CO₂ de la red española
 0,258 kg/kWh (MITECO 2025). Modelo de pérdidas coherente con PVGIS. El sobrecoste de la
 estructura elevada es una asunción ajustable, no un dato. Este informe es una estimación
 para orientar la decisión; el proyecto de detalle corresponde a un instalador autorizado.
</div>
</body></html>"""
