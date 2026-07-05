"""Croquis SVG de la pérgola agrivoltaica — sección transversal, estilo plano técnico.

Dibujado a código para que las cifras (altura, luz al pasto) salgan del escenario del
usuario, no de una imagen estática. Escala: 35 px por metro sobre suelo en y=252.
"""
from __future__ import annotations

from app.core.marca import GRIS, PIZARRA

SOL = "#d98a26"
PASTO = "#3d8f5f"
PANEL = "#274653"
CIELO_LUZ = "#f7e9c9"


def _vaca(x: float, y: float, grazing: bool = False) -> str:
    """Silueta pictograma de vaca (vista lateral, mirando a la izquierda).

    y = línea de suelo; alzada a la cruz ~1,4 m => ~49 px.
    """
    if grazing:  # cuello bajando hacia el pasto
        cuello = (f'<path d="M {x - 15} {y - 38} L {x - 28} {y - 15}" stroke="{PIZARRA}" '
                  f'stroke-width="9" stroke-linecap="round" fill="none"/>')
        cabeza = f'<ellipse cx="{x - 31}" cy="{y - 11}" rx="7.5" ry="5.5"/>'
        oreja = f'<ellipse cx="{x - 27}" cy="{y - 18}" rx="3.5" ry="2.5"/>'
    else:  # erguida, cabeza a la altura del lomo
        cuello = (f'<path d="M {x - 14} {y - 40} L {x - 29} {y - 48}" stroke="{PIZARRA}" '
                  f'stroke-width="9" stroke-linecap="round" fill="none"/>')
        cabeza = f'<ellipse cx="{x - 33}" cy="{y - 49}" rx="7.5" ry="5.5"/>'
        oreja = f'<ellipse cx="{x - 29}" cy="{y - 56}" rx="3.5" ry="2.5"/>'
    return (
        f'<g fill="{PIZARRA}" opacity=".85">'
        f'{cuello}{cabeza}{oreja}'
        f'<ellipse cx="{x}" cy="{y - 36}" rx="23" ry="13"/>'                # cuerpo
        f'<rect x="{x - 19}" y="{y - 28}" width="5" height="28" rx="2"/>'   # patas
        f'<rect x="{x - 10}" y="{y - 26}" width="5" height="26" rx="2"/>'
        f'<rect x="{x + 7}" y="{y - 26}" width="5" height="26" rx="2"/>'
        f'<rect x="{x + 15}" y="{y - 28}" width="5" height="28" rx="2"/>'
        f'<path d="M {x + 21} {y - 42} q 9 5 7 18" stroke="{PIZARRA}" stroke-width="3" '
        f'fill="none" stroke-linecap="round"/>'                             # rabo
        f"</g>"
    )


def pergola_svg(luz_pasto_pct: float, altura_m: float = 4.0) -> str:
    """Sección transversal acotada de la pérgola con el reparto luz/sombra del escenario."""
    y_suelo = 252
    px_m = 35.0
    y_viga = y_suelo - altura_m * px_m  # 4 m => 112
    luz = f"{luz_pasto_pct:.0f}".replace(".", ",")

    # Tres módulos inclinados sobre la viga, con huecos entre ellos (por ahí entra la luz).
    modulos = ""
    sombras = ""
    for x0 in (150, 310, 470):
        modulos += (f'<line x1="{x0}" y1="{y_viga - 4}" x2="{x0 + 120}" y2="{y_viga - 34}" '
                    f'stroke="{PANEL}" stroke-width="9" stroke-linecap="round"/>')
        sombras += (f'<rect x="{x0 + 14}" y="{y_suelo - 3}" width="96" height="5" rx="2" '
                    f'fill="{PIZARRA}" opacity=".18"/>')

    # Haces de luz por los huecos entre módulos (y por delante de la primera hilera).
    # class="haz"/"rayos": ganchos para animar el croquis en la portada (CSS).
    haces = ""
    for x0 in (272, 432):
        haces += (f'<polygon class="haz" points="{x0},{y_viga - 30} {x0 + 38},{y_viga - 30} '
                  f'{x0 + 58},{y_suelo} {x0 + 6},{y_suelo}" fill="{CIELO_LUZ}" opacity=".8"/>')

    # El tag de apertura va en UNA línea: los tags multilínea rompen el parser
    # markdown de Streamlit cuando el SVG no viene envuelto en un bloque <div>.
    return f"""<svg viewBox="0 0 720 300" role="img" xmlns="http://www.w3.org/2000/svg" aria-label="Sección de la pérgola: placas a {altura_m:.0f} metros, vacas pastando debajo" style="max-width:720px;width:100%;font-family:inherit">
  <!-- sol -->
  <circle cx="72" cy="46" r="17" fill="{SOL}"/>
  <g class="rayos" style="transform-origin:72px 46px" stroke="{SOL}" stroke-width="3"
     stroke-linecap="round">
    <line x1="72" y1="14" x2="72" y2="22"/><line x1="72" y1="70" x2="72" y2="78"/>
    <line x1="40" y1="46" x2="48" y2="46"/><line x1="96" y1="46" x2="104" y2="46"/>
    <line x1="49" y1="23" x2="55" y2="29"/><line x1="89" y1="63" x2="95" y2="69"/>
    <line x1="95" y1="23" x2="89" y2="29"/><line x1="55" y1="63" x2="49" y2="69"/>
  </g>
  {haces}
  <!-- suelo y pasto -->
  <rect x="30" y="{y_suelo}" width="660" height="10" fill="{PASTO}" opacity=".9" rx="2"/>
  <g stroke="{PASTO}" stroke-width="2" stroke-linecap="round">
    <line x1="60" y1="{y_suelo}" x2="60" y2="{y_suelo - 7}"/>
    <line x1="97" y1="{y_suelo}" x2="97" y2="{y_suelo - 6}"/>
    <line x1="258" y1="{y_suelo}" x2="258" y2="{y_suelo - 7}"/>
    <line x1="420" y1="{y_suelo}" x2="420" y2="{y_suelo - 6}"/>
    <line x1="583" y1="{y_suelo}" x2="583" y2="{y_suelo - 7}"/>
    <line x1="648" y1="{y_suelo}" x2="648" y2="{y_suelo - 6}"/>
  </g>
  {sombras}
  <!-- estructura: postes + viga -->
  <line x1="170" y1="{y_suelo}" x2="170" y2="{y_viga}" stroke="{GRIS}" stroke-width="7"/>
  <line x1="360" y1="{y_suelo}" x2="360" y2="{y_viga}" stroke="{GRIS}" stroke-width="7"/>
  <line x1="550" y1="{y_suelo}" x2="550" y2="{y_viga}" stroke="{GRIS}" stroke-width="7"/>
  <line x1="140" y1="{y_viga}" x2="600" y2="{y_viga}" stroke="{GRIS}" stroke-width="5"/>
  {modulos}
  <!-- vacas -->
  {_vaca(250, y_suelo)}
  {_vaca(462, y_suelo, grazing=True)}
  <!-- cota de altura -->
  <g stroke="{PIZARRA}" stroke-width="1.5">
    <line x1="640" y1="{y_suelo}" x2="640" y2="{y_viga}"/>
    <line x1="633" y1="{y_suelo}" x2="647" y2="{y_suelo}"/>
    <line x1="633" y1="{y_viga}" x2="647" y2="{y_viga}"/>
  </g>
  <text x="652" y="{(y_suelo + y_viga) / 2}" font-size="14" font-weight="600"
        fill="{PIZARRA}" dominant-baseline="middle">{altura_m:.0f} m</text>
  <!-- etiquetas -->
  <text x="140" y="{y_viga - 46}" font-size="13" fill="{PIZARRA}" font-weight="600">Placas sobre pérgola</text>
  <text x="180" y="{y_suelo + 34}" font-size="13" fill="{GRIS}">El pasto sigue debajo: pasan las vacas y el tractor</text>
  <text x="422" y="{y_viga - 46}" font-size="13" fill="#8f5a10">Por los huecos entra luz: {luz} % llega al pasto</text>
  <line x1="455" y1="{y_viga - 38}" x2="466" y2="{y_suelo - 30}" stroke="#8f5a10"
        stroke-width="1.2" stroke-dasharray="3 3"/>
</svg>"""
