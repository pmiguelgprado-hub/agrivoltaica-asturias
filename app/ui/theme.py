"""Tema visual compartido — paleta renovable verde, Asturias rural, profesional.

Sin emojis ni imágenes. IBM Plex Sans. Una sola fuente de verdad de color/estilo para
todas las ventanas (streamlit_app + app/ui/views/*).
"""
from __future__ import annotations

import streamlit as st

# Identidad de producto: fuente única en core (la comparte el informe imprimible).
from app.core.marca import BRAND, BRAND_A, BRAND_B, TAGLINE

# Paleta (verde natural asturiano + teal secundario + acento solar puntual)
VERDE = "#15734a"      # brand primario
VERDE2 = "#2e9e6b"     # energía / positivo
MUSGO = "#eaf3ee"      # tinte verde claro
TEAL = "#2b7a78"       # secundario frío
SOL = "#d98a26"        # acento solar (uso puntual)
PIZARRA = "#1c2a30"    # texto
GRIS = "#5c6b71"
LINEA = "#e3e9e7"
GRIS_CLARO = "#eef2f0"

# Layout común de las figuras Plotly
PLOT = dict(
    paper_bgcolor="white", plot_bgcolor="white",
    font=dict(family="IBM Plex Sans, sans-serif", size=14, color=PIZARRA),
    margin=dict(l=10, r=10, t=44, b=10),
)

_CSS = f"""
<style>
  @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;700&display=swap');
  html, body, [class*="css"], [class*="st-"] {{ font-family: 'IBM Plex Sans', sans-serif; }}
  /* no romper las ligaduras de los iconos Material (botón colapsar sidebar, etc.) */
  [data-testid="stIconMaterial"], .material-icons, .material-symbols-rounded,
  .material-symbols-outlined {{
    font-family: 'Material Symbols Rounded', 'Material Symbols Outlined', 'Material Icons' !important;
  }}
  .stApp {{ background: #ffffff; }}
  .block-container {{ max-width: 1180px; padding-top: 3.2rem; }}
  /* ---- panel lateral: cabina en pino oscuro (colores base en config.toml) ---- */
  [data-testid="stSidebar"] {{ border-right: 1px solid #0a2117; }}
  /* wordmark dos tonos en la cabecera del panel (pseudos ordenados por flex) */
  [data-testid="stSidebarHeader"] {{ align-items: center; padding-bottom: .25rem; }}
  [data-testid="stSidebarHeader"]::before {{
    content: "{BRAND_A}"; order: -2; font-family: 'Space Grotesk', sans-serif;
    font-weight: 700; font-size: 1.45rem; letter-spacing: -.02em; color: #f2f8f4;
    padding-left: .35rem;
  }}
  [data-testid="stSidebarHeader"]::after {{
    content: "{BRAND_B}"; order: -1; margin-right: auto;
    font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 1.45rem;
    letter-spacing: -.02em; color: #eda73f;
  }}
  /* navegación sobre oscuro: activa con barra lateral clara */
  [data-testid="stSidebarNav"] {{ padding-top: .2rem; }}
  [data-testid="stSidebarNav"] a span {{ color: #c9dcd2; font-weight: 500; }}
  [data-testid="stSidebarNav"] a {{ border-left: 3px solid transparent; border-radius: 0 .5rem .5rem 0; }}
  [data-testid="stSidebarNav"] a:hover {{ background: rgba(234,243,238,.07); }}
  [data-testid="stSidebarNav"] a[aria-current="page"] {{
    background: rgba(234,243,238,.10); border-left-color: #eda73f; }}
  [data-testid="stSidebarNav"] a[aria-current="page"] span {{ color: #ffffff; font-weight: 700; }}
  /* grupos del escenario (expanders) integrados en el panel oscuro */
  [data-testid="stSidebar"] [data-testid="stExpander"] {{ border: none; }}
  [data-testid="stSidebar"] [data-testid="stExpander"] summary {{
    font-weight: 700; font-size: .8rem; text-transform: uppercase; letter-spacing: .07em;
    color: #9fc6b2; }}
  [data-testid="stSidebar"] [data-testid="stExpander"] summary:hover {{ color: #d9ece1; }}
  [data-testid="stSidebar"] hr {{ border-color: rgba(234,243,238,.12); }}
  /* sin botón Deploy (chrome de Streamlit) */
  [data-testid="stAppDeployButton"] {{ display: none; }}
  /* marca sobre el título de cada página */
  .brandline {{ font-size: .72rem; font-weight: 700; color: {VERDE}; text-transform: uppercase;
               letter-spacing: .12em; margin-bottom: .35rem; }}
  /* títulos de sección: etiqueta alta, sin adornos */
  .sech {{ font-size: .8rem; font-weight: 700; color: {VERDE}; text-transform: uppercase;
          letter-spacing: .08em; margin: 1.7rem 0 .2rem 0; }}
  .sech.teal {{ color: {TEAL}; }} .sech.sol {{ color: #8f5a10; }}
  .subc {{ color: {GRIS}; font-size: .88rem; margin: .15rem 0 .9rem 0; }}
  /* KPI cards: sombra tintada de verde, respuesta al cursor, numerales display */
  .kpi {{ background:#fff; border:1px solid {LINEA}; border-top:3px solid {GRIS};
         border-radius:.7rem; padding:.95rem 1.05rem;
         box-shadow:0 1px 3px rgba(15,43,31,.08);
         transition: box-shadow .2s ease, transform .2s ease; }}
  .kpi:hover {{ transform: translateY(-2px); box-shadow:0 6px 16px rgba(15,43,31,.14); }}
  .kpi.green {{ border-top-color:{VERDE}; }} .kpi.g2 {{ border-top-color:{VERDE2}; }}
  .kpi.teal {{ border-top-color:{TEAL}; }} .kpi.sol {{ border-top-color:{SOL}; }}
  /* label reserva 2 líneas exactas: los valores de una fila quedan a la misma altura */
  .kpi-l {{ font-size:.74rem; font-weight:600; color:{GRIS}; text-transform:uppercase;
           letter-spacing:.045em; line-height:1.35; min-height:2.7em;
           display:flex; align-items:flex-end; }}
  .kpi.hero {{ min-height:8.6rem; display:flex; flex-direction:column; }}
  .kpi.hero .kpi-u {{ margin-top:auto; }}
  /* el valor nunca parte el número: nowrap + tamaño fluido según ancho de ventana */
  .kpi-v {{ font-family:'Space Grotesk', sans-serif;
           font-size:clamp(1.25rem, 1.1vw + .85rem, 1.85rem); font-weight:700;
           color:{PIZARRA}; line-height:1.1; margin-top:.15rem; letter-spacing:-.01em;
           white-space:nowrap; font-variant-numeric:tabular-nums; }}
  .kpi-u {{ font-size:.8rem; color:{GRIS}; }}
  .kpi.hero .kpi-v {{ font-size:clamp(1.35rem, 1.5vw + .85rem, 2.25rem); }}
  /* título de página en tipografía display */
  .pagetitle {{ font-family:'Space Grotesk', sans-serif; font-size:1.65rem; font-weight:700;
               letter-spacing:-.02em; color:{PIZARRA}; }}
  /* veredicto accesible */
  .verdict {{ background:{MUSGO}; border:1px solid #cfe6da;
             border-radius:.7rem; padding:1.15rem 1.3rem; font-size:1.05rem; line-height:1.6;
             color:{PIZARRA}; }}
  .srcnote {{ font-size:.75rem; color:{GRIS}; margin-top:.4rem; line-height:1.5; }}
  .srcnote a {{ color:{TEAL}; }}
  /* pie de página */
  .foot {{ margin-top:3rem; border-top:1px solid {LINEA}; padding-top:.8rem;
          font-size:.75rem; color:{GRIS}; line-height:1.5; }}
  /* ---- portada ---- */
  @keyframes fadeUp {{ from {{ opacity:0; transform:translateY(14px); }}
                       to {{ opacity:1; transform:none; }} }}
  @keyframes girar {{ to {{ transform:rotate(360deg); }} }}
  @keyframes pulso {{ from {{ opacity:.35; }} to {{ opacity:.9; }} }}
  .anim {{ opacity:0; animation:fadeUp .6s ease-out forwards; }}
  .a1 {{ animation-delay:.05s; }} .a2 {{ animation-delay:.18s; }}
  .a3 {{ animation-delay:.32s; }} .a4 {{ animation-delay:.46s; }}
  .a5 {{ animation-delay:.60s; }} .a6 {{ animation-delay:.74s; }}
  .croq .rayos {{ animation:girar 48s linear infinite; }}
  .croq .haz {{ animation:pulso 3.6s ease-in-out infinite alternate; }}
  @media (prefers-reduced-motion: reduce) {{
    .anim {{ animation:none; opacity:1; }}
    .croq .rayos, .croq .haz {{ animation:none; }}
  }}
  .hero {{ padding-top:1.2rem; }}
  .hero-brand {{ font-family:'Space Grotesk', sans-serif; font-weight:700;
                font-size:1.3rem; letter-spacing:-.02em; color:{VERDE}; }}
  .hero-brand span {{ color:{SOL}; }}
  .hero-h1 {{ font-family:'Space Grotesk', sans-serif; font-size:clamp(2rem, 4vw, 3.1rem);
             font-weight:700; letter-spacing:-.025em; line-height:1.08; color:{PIZARRA};
             margin:.5rem 0 .6rem; text-wrap:balance; }}
  .hero-sub {{ color:{GRIS}; font-size:1.06rem; line-height:1.6; max-width:38rem;
              margin:0 0 .4rem; }}
  .hero-sec {{ font-size:.95rem; color:{GRIS}; margin:1.6rem 0 .7rem; }}
  /* CTA: los page_link de la portada como botones */
  [data-testid="stPageLink"] a {{ background:{VERDE}; border-radius:.6rem;
      padding:.55rem 1.2rem; transition:background .2s ease, transform .2s ease; }}
  [data-testid="stPageLink"] a span {{ color:#fff !important; font-weight:600; }}
  [data-testid="stPageLink"] a:hover {{ background:#0f5c3a; transform:translateY(-1px); }}
  [data-testid="stPageLink"] a[data-testid="stPageLink-NavLink"] p {{ color:#fff; }}
  /* tarjetas de granja tipo */
  .preset-row {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(200px, 1fr));
                gap:1rem; margin:.2rem 0 1.4rem; }}
  .preset {{ display:block; background:#fff; border:1px solid {LINEA};
            border-top:3px solid {VERDE2}; border-radius:.7rem; padding:1rem 1.1rem;
            text-decoration:none; box-shadow:0 1px 3px rgba(15,43,31,.08);
            transition:box-shadow .2s ease, transform .2s ease; }}
  .preset:hover {{ transform:translateY(-3px); box-shadow:0 8px 20px rgba(15,43,31,.16);
                  text-decoration:none; }}
  .preset-n {{ font-weight:700; color:{PIZARRA}; }}
  .preset-d {{ font-size:.83rem; color:{GRIS}; margin-top:.15rem; }}
  .preset-v {{ font-family:'Space Grotesk', sans-serif; font-size:1.5rem; font-weight:700;
              color:{VERDE}; margin-top:.4rem; font-variant-numeric:tabular-nums; }}
  /* pasos */
  .pasos {{ display:flex; gap:1.4rem; flex-wrap:wrap; margin:1rem 0 .6rem; }}
  .paso {{ color:{GRIS}; font-size:.92rem; display:flex; align-items:center; gap:.55rem; }}
  .paso b {{ font-family:'Space Grotesk', sans-serif; color:{VERDE}; font-size:1.15rem;
            background:{MUSGO}; border-radius:50%; width:2rem; height:2rem;
            display:inline-flex; align-items:center; justify-content:center; }}
  /* tablas markdown de dos columnas sin cabecera: fuera la fila de th vacíos */
  [data-testid="stMarkdownContainer"] table thead tr:not(:has(th:not(:empty))) {{ display: none; }}
  /* En pantallas pequeñas la sidebar arranca cerrada y el ganadero no ve dónde están
     sus datos: aviso una línea, solo móvil y solo con el panel cerrado. */
  @media (max-width: 640px) {{
    .stApp:has([data-testid="stSidebar"][aria-expanded="false"])
    [data-testid="stMainBlockContainer"]::before {{
      content: "Tus datos (vacas, placas, precio) están en el menú: toca las flechas de arriba a la izquierda.";
      display: block; background: {MUSGO}; border: 1px solid #cfe6da; border-radius: .6rem;
      padding: .6rem .8rem; margin-bottom: 1rem; font-size: .84rem; color: {PIZARRA};
      line-height: 1.45;
    }}
  }}
  /* file_uploader en español: fuera instrucciones en inglés, botón "Elegir archivo" */
  [data-testid="stFileUploaderDropzoneInstructions"] {{ display:none; }}
  [data-testid="stFileUploaderDropzone"] {{ padding:.5rem 1rem; }}
  [data-testid="stFileUploaderDropzone"] button p {{ font-size:0; }}
  [data-testid="stFileUploaderDropzone"] button p::after {{ content:"Elegir archivo"; font-size:.9rem; }}
</style>
"""


def inject() -> None:
    st.markdown(_CSS, unsafe_allow_html=True)


def es(n: float, dec: int = 0) -> str:
    """Formato español: punto de miles, coma decimal."""
    s = f"{n:,.{dec}f}"
    return s.replace(",", "·").replace(".", ",").replace("·", ".")


def kpi(col, clase: str, label: str, value: str, unit: str = "", hero: bool = False) -> None:
    h = " hero" if hero else ""
    col.markdown(
        f'<div class="kpi {clase}{h}"><div class="kpi-l">{label}</div>'
        f'<div class="kpi-v">{value}</div><div class="kpi-u">{unit}</div></div>',
        unsafe_allow_html=True,
    )


def header(titulo: str, sub: str) -> None:
    st.markdown(
        f'<div class="brandline">{BRAND}</div>'
        f'<div class="pagetitle">{titulo}</div>'
        f'<div style="color:{GRIS};font-size:.95rem;margin:.3rem 0 .2rem">{sub}</div>',
        unsafe_allow_html=True)
    st.divider()


def footer() -> None:
    st.markdown(
        f'<div class="foot"><b>{BRAND}</b> · {TAGLINE}. Recurso solar: PVGIS v5.2 '
        '(JRC, Comisión Europea) · Mercado eléctrico: Red Eléctrica de España. '
        'Los resultados son una estimación para orientar la decisión; el proyecto '
        'de detalle corresponde a un instalador autorizado.</div>',
        unsafe_allow_html=True)


def sech(texto: str, clase: str = "") -> None:
    st.markdown(f'<div class="sech {clase}">{texto}</div>', unsafe_allow_html=True)


def subc(texto: str) -> None:
    st.markdown(f'<div class="subc">{texto}</div>', unsafe_allow_html=True)
