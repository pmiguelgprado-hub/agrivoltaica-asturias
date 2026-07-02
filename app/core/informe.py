"""Genera un informe imprimible (HTML autocontenido) del escenario calculado.

Sirve de memoria base para la beca y de hoja que el ganadero puede imprimir/compartir
(banco, cooperativa, oficina comarcal). Función pura: recibe los resultados ya calculados
y devuelve HTML. Sin dependencias de UI. Identidad visual alineada con la app (Teitu:
verde/azul/naranja sobre blanco, sans-serif).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date

from app.core.economics import VIDA_UTIL_ANIOS
from app.core.legal import MARCO_LEGAL, ESTADOS

VERDE = "#107c41"
AZUL = "#0a6ed1"
NARANJA = "#ea7600"
GRIS = "#5b6b7b"
TINTA = "#1b2733"
BORDE = "#e3e8ee"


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
    # supuestos económicos (opcionales, para la tabla de parámetros)
    ayuda_eur: float = 0.0
    ayuda_pct: float = 0.0
    premium_pct: float = 0.0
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


def _anios(v: float) -> str:
    """Años de payback con guarda: si supera la vida útil, texto honesto (no 'inf')."""
    if not math.isfinite(v) or v > VIDA_UTIL_ANIOS:
        return f"no se amortiza en {VIDA_UTIL_ANIOS} años"
    return f"{_es(v, 1)} años"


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


def _bloque_legal() -> str:
    """Marco legal y ayudas (citado en fuente oficial)."""
    filas = []
    for it in MARCO_LEGAL:
        etiqueta, color = ESTADOS[it.estado]
        filas.append(
            f'<p style="margin:.5rem 0"><b>{it.tema}</b> '
            f'<span class="badge" style="background:{color}">{etiqueta}</span><br>'
            f'<span style="font-size:12pt">{it.resumen}</span><br>'
            f'<span class="src">{it.norma} · '
            f'<a href="{it.fuente_url}">{it.fuente_label}</a></span></p>')
    return ("<h2>Marco legal y ayudas</h2>\n"
            '<p class="src">La rentabilidad se sostiene sin ayudas; las ayudas son un extra. '
            "Fuentes oficiales:</p>\n" + "\n".join(filas))


def _tabla_parametros(d: DatosInforme) -> str:
    """Tabla de los supuestos del escenario, para que el cálculo sea auditable."""
    filas = [
        ("Vacas", f"{_es(d.vacas)}"),
        ("Potencia fotovoltaica", f"{_es(d.kwp)} kWp"),
        ("Luz que llega al pasto", f"{_es(d.luz_pasto_pct)} %"),
        ("Consumo anual de la granja", f"{_es(d.consumo_anual_kwh)} kWh"),
        ("Sobrecoste de la pérgola elevada", f"+{_es(d.premium_pct)} % (asunción ajustable)"),
        ("Ayuda a la inversión",
         f"{_es(d.ayuda_pct)} % ({_es(d.ayuda_eur)} €)" if d.ayuda_eur > 0 else "sin ayuda"),
    ]
    celdas = "".join(f"<tr><td>{k}</td><td><b>{v}</b></td></tr>" for k, v in filas)
    return f'<table class="params">{celdas}</table>'


def informe_html(d: DatosInforme) -> str:
    """Construye el HTML imprimible del informe."""
    hoy = date.today().isoformat()
    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<title>Teitu — informe agrivoltaico · {d.ubicacion}</title>
<style>
 @media print {{ .noprint {{ display:none }} }}
 body {{ font-family: 'IBM Plex Sans', 'Segoe UI', system-ui, sans-serif; font-size: 13pt;
        color:{TINTA}; max-width: 820px; margin: 2rem auto; line-height: 1.55;
        padding: 0 1rem; }}
 .marca {{ font-size: 26pt; font-weight: 700; color:{VERDE}; letter-spacing:-.02em;
          margin: 0; }}
 .marca small {{ font-size: 13pt; font-weight: 500; color:{TINTA}; }}
 h2 {{ font-size: 15pt; color:{TINTA}; border-left: 5px solid {AZUL};
      padding-left:.5rem; margin-top: 1.6rem; }}
 .kpi {{ display:inline-block; min-width: 30%; margin:.4rem 1rem .4rem 0 }}
 .kpi b {{ font-size: 18pt; color:{VERDE}; display:block }}
 .src {{ font-size: 10pt; color:{GRIS} }}
 .badge {{ display:inline-block; color:#fff; font-size:9pt; font-weight:700;
          border-radius:99px; padding:.05rem .55rem; vertical-align:middle; }}
 table.params {{ border-collapse: collapse; width: 100%; font-size: 12pt; }}
 table.params td {{ border: 1px solid {BORDE}; padding: .35rem .7rem; }}
 a {{ color:{AZUL}; }}
</style></head><body>
<p class="marca">Teitu <small>— sol y pasto en la misma finca</small></p>
<p class="src">Estudio de agrivoltaica ganadera · {d.ubicacion} · {hoy}</p>

<h2>El escenario</h2>
<p>{d.vacas} vacas · sistema fotovoltaico de <b>{_es(d.kwp)} kWp</b> elevado sobre el prado,
 como un teitu: refugio para el ganado, energía para la granja.</p>
{_tabla_parametros(d)}

<h2>Lo que produce y ahorra</h2>
<div class="kpi">Energía al año<b>{_es(d.energia_anual_kwh)} kWh</b></div>
<div class="kpi">Cubre tu gasto<b>{_es(d.cobertura_pct)} %</b></div>
<div class="kpi">Ahorro anual<b>{_es(d.ahorro_anual_eur)} €</b></div>
<div class="kpi">Inversión<b>{_es(d.capex_eur)} €</b></div>
<div class="kpi">Se paga en<b>{_anios(d.payback_ayuda_anios)}*</b></div>
<div class="kpi">Coste de tu kWh<b>{_es(d.lcoe_eur_kwh,3)} €</b></div>
<p class="src">*Con ayuda a fondo perdido. Sin ninguna ayuda: {_anios(d.payback_anios)}.
 Autoconsumo {_es(d.autoconsumo_pct)} % (calculado hora a hora). Red ~0,18 €/kWh.</p>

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
<p class="src">Fuentes: recurso solar de PVGIS v5.2 · consumo 516 kWh/vaca·año (estudio
 Castilla y León) · CAPEX FV 800-1.400 €/kWp (mercado ES 2026) · THI NRC 1971 · factor de
 CO₂ de la red española 0,258 kg/kWh (MITECO 2025). Modelo de pérdidas coherente con PVGIS.
 El sobrecoste de la estructura elevada es una asunción ajustable, no un dato.</p>
</body></html>"""
